"""Read public provider metadata under the existing free-project policy."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import os
from pathlib import Path

import requests

from scripts import capacity_15b as batch, cloudflare_editorial as cloud, gemini_tts
from scripts.editorial_llm import _remaining_quota
from scripts.editorial_state import EditorialState


def known_free_key():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if len(key) < 24 or key == os.getenv("GEMINI_IMAGE_API_KEY", "").strip():
        return None
    expected = (
        "321374e22a95c757e359ab60730947f991f5c83f20d742cb9cba2b035703aa9ddaa98228bc9b2fe248852b994e358622ae317ada67a62aded8350df96c64244b",
        "3a95c38c531b50816ced81247cf00481ca8564d05691d7432d7f4858ea664183cd3b5830c70475cc875248b71badbe6e33669f3960ec03e4533de6da70bff89c",
    )
    # Match the owner-approved unbilled project key identifiers from the 15G gate.
    candidate = hashlib.scrypt(key[-4:].encode(), salt=bytes.fromhex("a574df2261b967d6b81b6d944fce51c8e18999938b4e548fb4cf9d014236aed7"),
                               n=2**17, r=8, p=1, maxmem=250_000_000)
    return key if any(hmac.compare_digest(candidate, bytes.fromhex(digest)) for digest in expected) else None


def probe(out):
    key = known_free_key()
    gemini = {"model": gemini_tts.MODEL, "owner_approved_key_matched": bool(key),
              "http_status": None, "metadata_requests": 0, "project_remaining": None}
    if key:
        gemini["metadata_requests"] = 1
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + gemini_tts.MODEL
        try:
            response = requests.get(url, headers={"x-goog-api-key": key}, timeout=(5, 12), allow_redirects=False)
            gemini["http_status"] = response.status_code
        except requests.RequestException:
            pass
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    remaining, status = _remaining_quota({"Authorization": "Bearer " + key}, requests.get) if key else (None, None)
    openrouter = {"configured": bool(key), "http_status": status, "free_daily_remaining": remaining,
                  "metadata_requests": int(bool(key)), "inference_calls": 0}
    workers = cloud.CloudflareEditorial(EditorialState(out.parent / ".providers.sqlite3"), "15n")
    confirmed = workers.check_plan() if cloud.cloudflare_available() else False
    cloudflare = {"configured": cloud.cloudflare_available(), "free_plan_confirmed": confirmed,
                  "http_status": workers.plan_http, "metadata_requests": workers.plan_checks,
                  "project_remaining_neurons": None, "inference_calls": 0}
    batch.write(out, {"gemini": gemini, "cloudflare": cloudflare, "openrouter": openrouter,
                      "paid_api_calls": 0, "inference_calls_in_probe": 0})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    probe(args.out)
