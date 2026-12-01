"""Facebook Pages publishing and restricted credential checks."""
from datetime import datetime, timezone
from urllib.parse import urlsplit

import requests

from scripts.instagram_publish import numeric_id

GRAPH = "https://graph.facebook.com/v27.0"
FB_SCOPES = {"pages_manage_posts", "pages_read_engagement", "pages_show_list"}
IG_SCOPES = {"instagram_basic", "instagram_content_publish", "pages_read_engagement"}
ALLOWED_METRIC_SCOPES = {"read_insights", "instagram_manage_insights"}


class MetaRequestError(RuntimeError):
    def __init__(self, operation, *, status=None, error=None, retry_after=None):
        self.operation = operation
        self.status = status
        self.code = error.get("code") if isinstance(error, dict) and type(error.get("code")) is int else None
        self.subcode = error.get("error_subcode") if isinstance(error, dict) and type(error.get("error_subcode")) is int else None
        self.reason = None
        if (self.code, self.subcode) == (200, 5258005):
            wording = " ".join(value for key in ("message", "error_user_title", "error_user_msg")
                               if isinstance((value := error.get(key)), str)).casefold()
            if "confirm" in wording and "account" in wording:
                self.reason = "meta_account_confirmation_required"
        self.throttled = status == 429 or self.code in {4, 17, 32, 613}
        self.ambiguous = status is None or status >= 500
        self.retry_after = int(retry_after) if isinstance(retry_after, str) and retry_after.isdecimal() and len(retry_after) <= 5 else 60
        super().__init__(f"Meta operation failed: {operation}")

    def diagnostic(self):
        return {k: v for k in ("operation", "status", "code", "subcode", "reason")
                if (v := getattr(self, k)) is not None}


def send(session, method, url, operation, *, token, data=None, upload=False):
    auth = ("OAuth " if upload else "Bearer ") + token
    headers = {"Authorization": auth, **(data if upload else {})}
    kwargs = {"params": data} if method == "GET" else {} if upload else {"data": data}
    try:
        response = session.request(method, url, headers=headers, allow_redirects=False,
                                   timeout=(8, 30), **kwargs)
    except requests.RequestException:
        raise MetaRequestError(operation) from None
    try:
        result = response.json()
    except ValueError:
        result = None
    if not 200 <= response.status_code < 300 or not isinstance(result, dict) or "error" in result:
        error = result.get("error") if isinstance(result, dict) else None
        status = response.status_code if not 200 <= response.status_code < 300 or error else None
        raise MetaRequestError(operation, status=status, error=error,
                               retry_after=response.headers.get("Retry-After"))
    return result


class MetaTokenValidityError(PermissionError):
    def __init__(self, kind, field, value):
        super().__init__("The Meta token validity window is missing or expired")
        self.diagnostic = {
            "operation": "token_validity",
            "token_type": kind,
            "field": field,
            "reported_epoch": value if type(value) is int and 0 <= value < 4_102_444_800 else None,
            "reported_type": type(value).__name__,
        }


def inspect_token(session, token, app_token, app_id, scopes, allowed_types, asset_ids, *, now=None):
    """Return non-secret debug metadata; missing scopes, app or expiry fails closed."""
    if not app_token or not numeric_id(app_id):
        raise PermissionError("Configure the protected Meta debugger credential and expected app ID")
    data = send(session, "GET", f"{GRAPH}/debug_token", "token_debug",
                token=app_token, data={"input_token": token}).get("data")
    if not isinstance(data, dict) or data.get("is_valid") is not True or str(data.get("app_id")) != app_id:
        raise PermissionError("Meta token is invalid or belongs to another app")
    kind = data.get("type")
    if kind not in allowed_types or (kind == "PAGE" and data.get("profile_id") is not None
                                     and str(data["profile_id"]) not in asset_ids):
        raise PermissionError("Unexpected Meta token type or asset")
    granted = data.get("scopes")
    if not isinstance(granted, list) or not scopes <= {x for x in granted if isinstance(x, str)}:
        raise PermissionError("The Meta token lacks required permissions")
    granular = data.get("granular_scopes") or []
    if not isinstance(granular, list):
        raise PermissionError("The Meta token returned invalid granular permissions")
    for entry in granular:
        if isinstance(entry, dict) and entry.get("scope") in scopes and "target_ids" in entry:
            targets = entry["target_ids"]
            if not isinstance(targets, list) or not asset_ids.intersection(str(x) for x in targets):
                raise PermissionError("The Meta token permission does not cover this asset")
    instant = (now or datetime.now(timezone.utc)).timestamp()
    checked = {}
    for key in ("expires_at", "data_access_expires_at"):
        value = data.get(key)
        if value is None and key == "data_access_expires_at":
            checked[key] = None
            continue
        if type(value) is not int or value < 0 or (value and value <= instant):
            raise MetaTokenValidityError(kind, key, value)
        checked[key] = value
    # A valid Meta USER token may have no separate token expiry. Its positive,
    # unexpired data-access deadline must still bound the use of that credential.
    if (checked["expires_at"] == 0 and kind != "PAGE"
            and not (kind == "USER" and checked["data_access_expires_at"])):
        raise MetaTokenValidityError(kind, "expires_at", 0)
    return {"type": kind, **checked, "granted_scopes": sorted(set(x for x in granted if isinstance(x, str))
            & (scopes | ALLOWED_METRIC_SCOPES))}


def meta_id(value):
    value = str(value) if type(value) is int else value
    if not isinstance(value, str) or len(value) > 82 or not all(numeric_id(x) for x in value.split("_")):
        raise MetaRequestError("invalid_media_id")
    return value


class FacebookPage:
    def __init__(self, env, *, session=None):
        self.page_id = env.get("IG_PAGE_ID")
        self.ig_id = env.get("IG_USER_ID")
        self.username = env.get("IG_EXPECTED_USERNAME")
        self.token = env.get("FB_PAGE_ACCESS_TOKEN")
        self.app_token = env.get("META_APP_ACCESS_TOKEN")
        self.app_id = env.get("META_APP_ID")
        self.session = session or requests.Session()
        if not self.token or not numeric_id(self.page_id) or not numeric_id(self.ig_id) or not self.username:
            raise PermissionError("Configure this brand's Facebook Page credential and linked Instagram identity")

    def request(self, method, path, operation, data=None):
        return send(self.session, method, f"{GRAPH}/{path}", operation, token=self.token, data=data)

    def verify(self):
        page = self.request("GET", "me", "page_identity", {"fields": "id,instagram_business_account{id,username}"})
        ig = page.get("instagram_business_account") or {}
        if (page.get("id") != self.page_id or ig.get("id") != self.ig_id
                or ig.get("username") != self.username):
            raise PermissionError("Facebook Page identity or linked Instagram account mismatch")
        credential = inspect_token(self.session, self.token, self.app_token, self.app_id, FB_SCOPES,
                                   {"PAGE"}, {self.page_id})
        return {"page_id": self.page_id, "instagram_username": self.username, "publish_scopes_verified": True,
                "credential": credential}

    def story_edge(self):
        return isinstance(self.request("GET", f"{self.page_id}/stories", "stories_access",
                                       {"limit": 1}).get("data"), list)

    def allocate(self, item):
        if item["kind"] == "story_image":
            result = self.request("POST", f"{self.page_id}/photos", "photo_upload",
                                  {"url": item["url"], "published": "false"})
            return {"id": meta_id(result.get("id"))}
        video = self.video_edge(item)
        result = self.request("POST", f"{self.page_id}/{video}", "video_start", {"upload_phase": "start"})
        media = meta_id(result.get("video_id"))
        upload = result.get("upload_url")
        try:
            address = urlsplit(upload or "")
            if (address.scheme != "https" or address.netloc != "rupload.facebook.com"
                    or address.query or address.fragment or address.path.rsplit("/", 1)[-1] != media
                    or "_" in media):
                raise ValueError
        except (TypeError, ValueError, AttributeError):
            raise MetaRequestError("unexpected_upload_url") from None
        return {"id": media, "upload_url": upload}

    @staticmethod
    def video_edge(item):
        return "video_reels" if item["kind"] == "reel" else "video_stories"

    def ready(self, item, remote):
        if item["kind"] == "story_image":
            return True
        status = self.request("GET", remote["id"], "video_status", {"fields": "status"}).get("status") or {}
        if status.get("video_status") in {"error", "expired"}:
            raise PermissionError("Facebook processing rejected this media")
        phase = (status.get("uploading_phase") or {}).get("status")
        if phase == "complete":
            return True
        return "needs_upload" if phase in {"not_started", "error"} else False

    def upload(self, item, remote):
        result = send(self.session, "POST", remote["upload_url"], "video_upload", token=self.token,
                      data={"file_url": item["url"]}, upload=True)
        if result.get("success") is not True:
            raise MetaRequestError("video_upload_unconfirmed")

    def published(self, item, remote):
        if item["kind"] == "reel":
            result = self.request("GET", remote["id"], "video_publish_status", {"fields": "status"})
            phase = (result.get("status") or {}).get("publishing_phase") or {}
            return remote["id"] if phase.get("publish_status") == "published" else None
        result = self.request("GET", f"{self.page_id}/stories", "stories_access", {"limit": 100})
        for row in result.get("data", []):
            if isinstance(row, dict) and str(row.get("media_id")) == remote["id"] and str(row.get("status")).upper() == "PUBLISHED":
                media_id = meta_id(row.get("post_id"))
                if remote.get("accepted_media_id", media_id) != media_id:
                    raise MetaRequestError("page_story_acknowledgement_mismatch")
                return media_id
        return None

    def publish(self, item, remote):
        edge = "photo_stories" if item["kind"] == "story_image" else self.video_edge(item)
        if item["kind"] == "story_image":
            data = {"photo_id": remote["id"]}
        else:
            data = {"upload_phase": "finish", "video_id": remote["id"],
                    "is_ai_generated": str(item["ai_generated"]).lower()}
            if item["kind"] == "reel":
                data.update(video_state="PUBLISHED", title=item["title"], description=item["captions"]["facebook"])
        result = self.request("POST", f"{self.page_id}/{edge}", "publish", data)
        if result.get("success") is not True:
            raise MetaRequestError("publish_unconfirmed")
        return None if item["kind"] == "reel" else meta_id(result.get("post_id"))
