"""Owner-approved Instagram batches. Account verification makes only GET requests."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit

import requests

from scripts.instagram_brand import profiles

META = "https://graph.facebook.com/v25.0"
META_UNIFIED = "https://graph.facebook.com/v27.0"
BRANDS = ("tarih", "bakim")
APPROVE = "I_APPROVE_THIS_POST"
TYPES = {"reel": (".mp4", "video/mp4"), "story_video": (".mp4", "video/mp4"),
         "story_image": (".jpg", "image/jpeg")}
MAX_BYTES = {"video/mp4": 1024**3, "image/jpeg": 8 * 1024**2}


def hex_sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def numeric_id(value):
    return isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,39}", value) is not None


def safe_public_url(url):
    if not isinstance(url, str) or not url.isascii() or any(char.isspace() for char in url):
        return False
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if (parsed.scheme != "https" or parsed.username is not None or parsed.port is not None
                or parsed.fragment or not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,63}", host)):
            return False
        try:
            ipaddress.ip_address(host)
        except ValueError:
            return not host.endswith((".local", ".localhost", ".internal", ".test", ".invalid"))
    except ValueError:
        pass
    return False


def publish(video_url, caption, approval_file, execute=False, session=None, base=None):
    """Keep legacy caller dry runs; live posting uses the bound batch workflow."""
    if not safe_public_url(video_url):
        raise ValueError("Public HTTPS media URL required")
    approval = json.loads(Path(approval_file).read_text(encoding="utf-8"))
    if approval.get("approved_by_owner") is not True or approval.get("content_reviewed") is not True:
        raise PermissionError("Explicit owner content approval missing")
    if execute:
        raise PermissionError("Run the approved Instagram batch workflow for live publication")
    return {"would_publish": True, "published": False, "reason": "dry_run"}


def load_approval(path, digest, brand, media_host, *, now=None):
    raw = Path(path).read_bytes()
    if not hex_sha(digest) or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Approval digest mismatch")
    approved = json.loads(raw)
    if (approved.get("approved_by_owner") is not True or approved.get("content_reviewed") is not True
            or approved.get("brand") != brand or not numeric_id(approved.get("ig_user_id"))):
        raise PermissionError("Owner approval must bind the brand and Instagram account ID")
    expires = datetime.fromisoformat(approved["expires_at"].replace("Z", "+00:00"))
    if expires.tzinfo is None or expires <= (now or datetime.now(timezone.utc)):
        raise PermissionError("The publication approval has expired")
    items = approved["items"]
    if not isinstance(items, list) or not 1 <= len(items) <= 11:
        raise ValueError("Approve between one and eleven items")
    kinds = Counter()
    seen = set()
    for item in items:
        if not isinstance(item, dict) or set(item) != {"kind", "url", "sha256", "caption"}:
            raise ValueError("Unexpected fields in approved media item")
        kind, url, sha, caption = (item[key] for key in ("kind", "url", "sha256", "caption"))
        if kind not in TYPES or not hex_sha(sha) or sha in seen or not safe_public_url(url):
            raise ValueError("Invalid or duplicate approved media")
        parsed = urlsplit(url)
        if (not media_host or parsed.hostname != media_host or parsed.query
                or parsed.path.rsplit("/", 1)[-1] != sha + TYPES[kind][0]):
            raise ValueError("Media must use the approved host and content-addressed file name")
        if not isinstance(caption, str) or len(caption) > 2200 or (kind != "reel" and caption):
            raise ValueError("Invalid caption for the approved media type")
        kinds[kind] += 1
        seen.add(sha)
    if kinds["reel"] > 1 or kinds["story_video"] + kinds["story_image"] > 10:
        raise ValueError("A batch can contain one Reel and up to ten Stories")
    return approved


def check_media(item, *, requester=requests, clock=time.monotonic):
    mime = TYPES[item["kind"]][1]
    digest = hashlib.sha256()
    size = 0
    deadline = clock() + 120
    try:
        response = requester.get(item["url"], stream=True, timeout=(8, 15), allow_redirects=False)
        with response:
            if response.status_code != 200 or response.headers.get("Content-Type", "").split(";")[0].strip() != mime:
                raise ValueError("Approved media URL or content type could not be verified")
            for chunk in response.iter_content(256 * 1024):
                size += len(chunk)
                if size > MAX_BYTES[mime] or clock() > deadline:
                    raise ValueError("Approved media exceeded download limits")
                digest.update(chunk)
    except requests.RequestException:
        raise RuntimeError("Approved media could not be downloaded") from None
    if not size or digest.hexdigest() != item["sha256"]:
        raise ValueError("Approved media bytes do not match the reviewed SHA-256")


class PublishingQuotaPermissionError(RuntimeError):
    """Meta requires content publishing permission to read the quota."""


class MetaVerificationError(RuntimeError):
    """A verification failure with diagnostic fields safe for Actions logs."""

    def __init__(self, stage, reason, *, status=None, error=None):
        self.diagnostic = {"stage": stage, "reason": reason}
        if type(status) is int:
            self.diagnostic["http_status"] = status
        if isinstance(error, dict):
            for key in ("code", "error_subcode"):
                value = error.get(key)
                if type(value) is int and 0 <= value < 10000000:
                    self.diagnostic[key] = value
        detail = f" (HTTP {status})" if type(status) is int else ""
        super().__init__(f"Meta verification failed at {stage}: {reason}{detail}")


class MetaClient:
    def __init__(self, kind, env, *, session=None):
        self.brand = kind
        self.auth_mode = env.get("IG_AUTH_MODE") or "facebook_page"
        self.business_id = env.get("IG_BUSINESS_ID")
        self.page_id = env.get("IG_PAGE_ID")
        self.account_id = env.get("IG_USER_ID")
        self.username = env.get("IG_EXPECTED_USERNAME", "").lower()
        self.target = profiles()["brands"][kind]["target_username"]
        self.account_type = env.get("IG_ACCOUNT_TYPE", "")
        self.token = env.get("IG_ACCESS_TOKEN")
        self.session = session or requests.Session()
        if self.auth_mode not in {"facebook_page", "unified"}:
            raise ValueError("Unsupported Instagram authentication mode")
        self.api = META_UNIFIED if self.auth_mode == "unified" else META
        self.facebook_user_token = env.get("IG_FACEBOOK_USER_TOKEN") if self.auth_mode == "facebook_page" else None
        if not self.token or not numeric_id(self.account_id):
            raise PermissionError("Configure the Instagram account ID and authorized Meta token")
        if self.auth_mode == "unified" and not numeric_id(self.business_id):
            raise PermissionError("Configure the linked Meta business portfolio ID")
        if self.auth_mode == "facebook_page" and not numeric_id(self.page_id):
            raise PermissionError("Configure the linked Facebook Page ID")
        if not re.fullmatch(r"[a-z0-9._]{1,30}", self.username):
            raise PermissionError("Confirm the existing Instagram handle in the protected brand environment")

    def request(self, method, route, data=None, *, verification_stage=None):
        token = self.token
        api = self.api
        if verification_stage and self.facebook_user_token:
            token = self.facebook_user_token
            api = META_UNIFIED  # Match the Graph version used to validate the Facebook user token.
        try:
            kwargs = {"params" if method == "GET" else "data": data}
            response = self.session.request(method, f"{api}/{route}", allow_redirects=False, timeout=(8, 30),
                                            headers={"Authorization": f"Bearer {token}"}, **kwargs)
        except requests.RequestException:
            if verification_stage:
                raise MetaVerificationError(verification_stage, "request_failed") from None
            raise RuntimeError(f"Meta {method} request failed. Check status before any retry.") from None
        if response.status_code != 200:
            if verification_stage:
                try:
                    payload = response.json()
                except ValueError:
                    payload = None
                error = payload.get("error") if isinstance(payload, dict) else None
                message = error.get("message") if isinstance(error, dict) and error.get("code") == 10 else None
                if (verification_stage == "publishing_quota" and response.status_code in {400, 403}
                        and isinstance(message, str) and "Requires instagram_content_publish permission" in message):
                    raise PublishingQuotaPermissionError("Meta requires content publishing permission to read the quota")
                raise MetaVerificationError(verification_stage, "api_rejected", status=response.status_code, error=error)
            raise RuntimeError(f"Meta {method} returned HTTP {response.status_code}. Check permissions and status.")
        try:
            result = response.json()
        except ValueError:
            if verification_stage:
                raise MetaVerificationError(verification_stage, "invalid_json", status=response.status_code) from None
            raise RuntimeError(f"Meta {method} response is invalid") from None
        if not isinstance(result, dict) or "error" in result:
            if verification_stage:
                error = result.get("error") if isinstance(result, dict) else None
                raise MetaVerificationError(verification_stage, "invalid_response", status=response.status_code, error=error)
            raise RuntimeError(f"Meta {method} did not confirm the operation")
        return result

    def authorized_account(self):
        if self.auth_mode == "facebook_page":
            page = self.request("GET", self.page_id, {"fields": "instagram_business_account{id,username}"},
                                verification_stage="page_link")
            return page.get("instagram_business_account") or {}
        business = self.request("GET", "me", {"fields": "client_business_id"}, verification_stage="portfolio_link")
        if business.get("client_business_id") != self.business_id:
            raise PermissionError("Meta token belongs to an unexpected business portfolio")
        assigned = self.request("GET", "me/assigned_instagram_accounts", {"fields": "id,username", "limit": 100},
                                verification_stage="assigned_accounts")
        accounts = assigned.get("data")
        if not isinstance(accounts, list):
            raise MetaVerificationError("assigned_accounts", "invalid_rows")
        return next((row for row in accounts if isinstance(row, dict) and row.get("id") == self.account_id), {})

    def verify(self, *, allow_missing_quota_permission=False):
        account = self.authorized_account()
        handle = account.get("username")
        if account.get("id") != self.account_id or not isinstance(handle, str) or handle.lower() not in {
                self.username, self.target}:
            raise PermissionError("Meta is linked to an unexpected Instagram account or handle")
        result = {"brand": self.brand, "auth_mode": self.auth_mode, "account_link_verified": True,
                  "handle_matched": True, "target_handle_active": handle.lower() == self.target,
                  "verification_credential": "facebook_user_secret" if self.facebook_user_token else "existing_secret",
                  "business_type_declared_by_owner": self.account_type == "BUSINESS"}
        if self.facebook_user_token:
            permissions = self.request("GET", "me/permissions", verification_stage="user_permissions").get("data")
            if not isinstance(permissions, list):
                raise MetaVerificationError("user_permissions", "invalid_rows")
            granted = {row.get("permission") for row in permissions if isinstance(row, dict)
                       and isinstance(row.get("permission"), str) and row.get("status") == "granted"}
            required = {"instagram_basic", "instagram_content_publish", "pages_read_engagement"}
            if not required <= granted:
                raise MetaVerificationError("user_permissions", "missing_required_scopes")
            result["granted_verification_scopes"] = sorted(granted & (required | {"pages_show_list", "ads_read", "ads_management"}))
        try:
            rows = self.request("GET", f"{self.account_id}/content_publishing_limit",
                                {"fields": "quota_usage,config"}, verification_stage="publishing_quota").get("data")
        except PublishingQuotaPermissionError:
            if not allow_missing_quota_permission:
                raise
            return {**result, "available_api_posts": None, "publishing_quota_status": "permission_required"}
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
            raise MetaVerificationError("publishing_quota", "missing_or_invalid_rows")
        config = rows[0].get("config")
        if not isinstance(config, dict):
            raise MetaVerificationError("publishing_quota", "invalid_config")
        used, cap = rows[0].get("quota_usage"), config.get("quota_total")
        if type(used) is not int or type(cap) is not int or not 0 <= used <= cap:
            raise MetaVerificationError("publishing_quota", "invalid_usage_or_total")
        duration = config.get("quota_duration")
        return {**result, "available_api_posts": cap - used, "quota_usage": used, "quota_total": cap,
                "quota_duration_seconds": duration if type(duration) is int and duration > 0 else None}

    def create(self, item):
        kind = item["kind"]
        data = {"media_type": "REELS" if kind == "reel" else "STORIES",
                "image_url" if kind == "story_image" else "video_url": item["url"]}
        if kind == "reel":
            data["caption"] = item["caption"]
        result = self.request("POST", f"{self.account_id}/media", data)
        container = result.get("id")
        if not numeric_id(container):
            raise RuntimeError("Meta did not confirm a valid media container ID")
        return container

    def status(self, container):
        return self.request("GET", container, {"fields": "status_code"}).get("status_code")

    def finish(self, container):
        for attempt in range(6):
            status = self.status(container)
            if status in {"FINISHED", "PUBLISHED"}:
                return status
            if status != "IN_PROGRESS":
                raise RuntimeError("Meta container cannot publish. Check the retained container status.")
            if attempt < 5:
                time.sleep(60)
        raise TimeoutError("Meta container still processing. Retry with this same container.")


def validate_batch(client, approved, *, require_quota=True):
    if approved["ig_user_id"] != client.account_id:
        raise PermissionError("Approval was issued for another Instagram account")
    if any(item["kind"].startswith("story_") for item in approved["items"]) and client.account_type != "BUSINESS":
        raise PermissionError("Confirm the Business account type in Meta before processing Stories")
    result = client.verify()
    if require_quota and len(approved["items"]) > result["available_api_posts"]:
        raise RuntimeError("This approved batch exceeds the remaining Meta quota")
    return result


def json_write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_suffix(".tmp")
    scratch.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    scratch.replace(path)


def prepare_batch(client, approved, digest, out, *, check=check_media):
    validate_batch(client, approved)
    if Path(out).exists():
        raise PermissionError("A container receipt already exists for this run")
    for item in approved["items"]:
        check(item)
    receipt = {"brand": client.brand, "account": client.account_id, "approval_sha256": digest,
               "containers": [], "published": False}
    for item in approved["items"]:
        container = client.create(item)
        receipt["containers"].append({"sha256": item["sha256"], "id": container})
        json_write(out, receipt)
    return receipt


def publish_batch(client, approved, digest, receipt, out, confirmation):
    if confirmation != APPROVE:
        raise PermissionError("Explicit owner publication confirmation missing")
    rows = receipt["containers"]
    ids = [row["id"] for row in rows]
    if (receipt.get("brand") != client.brand or receipt.get("account") != client.account_id
            or receipt.get("approval_sha256") != digest or receipt.get("published") is not False
            or [row["sha256"] for row in rows] != [item["sha256"] for item in approved["items"]]
            or not all(map(numeric_id, ids)) or len(set(ids)) != len(rows)):
        raise PermissionError("Prepared containers do not match the exact approved batch")
    status = validate_batch(client, approved, require_quota=False)
    statuses = [client.finish(container) for container in ids]
    if statuses.count("FINISHED") > status["available_api_posts"]:
        raise RuntimeError("This approved batch exceeds the remaining Meta quota")
    finished = []
    for container, state in zip(ids, statuses, strict=True):
        if state == "PUBLISHED":
            finished.append({"container_id": container, "status": "previously_published"})
        else:
            result = client.request("POST", f"{client.account_id}/media_publish", {"creation_id": container})
            media_id = result.get("id")
            if not numeric_id(media_id):
                raise RuntimeError("Meta did not return a publication ID. Check this same container before retrying.")
            finished.append({"container_id": container, "media_id": media_id, "status": "published"})
        json_write(out, {"brand": client.brand, "results": finished, "complete": len(finished) == len(rows)})
    return {"brand": client.brand, "complete": True, "items": len(finished)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "prepare", "publish"))
    parser.add_argument("--brand", choices=BRANDS, required=True)
    parser.add_argument("--approval-digest")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        client = MetaClient(args.brand, os.environ)
        if args.action == "verify":
            result = client.verify(allow_missing_quota_permission=True)
        else:
            if not hex_sha(args.approval_digest) or args.out is None:
                raise ValueError("The approved batch digest and output are required")
            path = Path("approval/instagram") / args.brand / (args.approval_digest + ".json")
            approved = load_approval(path, args.approval_digest, args.brand, os.getenv("IG_MEDIA_HOST"))
            if args.action == "prepare":
                receipt = prepare_batch(client, approved, args.approval_digest, args.out)
                result = {"brand": args.brand, "containers_created": len(receipt["containers"]), "published": False}
            else:
                if args.receipt is None:
                    raise ValueError("Trusted preparation receipt required")
                receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
                result = publish_batch(client, approved, args.approval_digest, receipt, args.out,
                                       os.getenv("IG_ALLOW_PUBLISH"))
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except MetaVerificationError as exc:
        print(json.dumps({"brand": args.brand, "action": args.action, **exc.diagnostic}), file=sys.stderr)
        return 1
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        # Do not emit exceptions that may contain secrets, URLs or operator-supplied data.
        print(f"Instagram {args.action} stopped ({type(exc).__name__}). Consult the protected configuration and receipt.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
