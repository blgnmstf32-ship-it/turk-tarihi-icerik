"""Keep the studio's SQLite queue in its private GitHub repository."""
import base64
from contextlib import closing
import hashlib
import time
import os
import sqlite3
from uuid import uuid4

import requests


REPOSITORY = "blgnmstf32-ship-it/media-studio-automation"
BRANCH = "main"
QUEUE = "queue/delivery.sqlite3"
API = f"https://api.github.com/repos/{REPOSITORY}"
BRAND_QUEUES = {"tarih": "queue/delivery-tarih.sqlite3", "bakim": "queue/delivery-bakim.sqlite3"}
SQLITE_HEADER = b"SQLite format 3\0"
MAX_BYTES = 20 * 1024 * 1024


class QueueUnavailable(Exception):
    """Remote state cannot be verified. Stop before sending requests to Meta."""


class RepositoryLedger:
    def __init__(self, token, *, session=None, queue=QUEUE):
        if not token:
            raise QueueUnavailable("The private queue credential is missing")
        if queue not in {QUEUE, "queue/commissioning.sqlite3", *BRAND_QUEUES.values()}:
            raise QueueUnavailable("Unexpected private queue path")
        self.session = session or requests.Session()
        self.headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28"}
        self.path = f"contents/{queue}"
        self.sha = None
        self.loaded = False

    def request(self, method, endpoint="", *, wait=time.sleep, **kwargs):
        for attempt in range(3):
            try:
                response = self.session.request(method, f"{API}/{endpoint}" if endpoint else API,
                                                headers=self.headers, timeout=(8, 25), allow_redirects=False,
                                                **kwargs)
            except requests.RequestException:
                raise QueueUnavailable("Private queue request outcome is unknown") from None
            # Reads are safe to repeat when GitHub answers with a transient 5xx (a 504 ended a
            # serving run on 6 Dec 2026); writes are never repeated here.
            if method != "GET" or response.status_code not in {500, 502, 503, 504} or attempt == 2:
                return response
            wait(5 * (attempt + 1))

    @staticmethod
    def blob_sha(data):
        return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data, usedforsecurity=False).hexdigest()

    def restore(self, path, *, allow_create=False):
        repo = self.request("GET")
        if repo.status_code != 200 or repo.json().get("private") is not True or repo.json().get("full_name") != REPOSITORY:
            raise QueueUnavailable("The private queue repository could not be verified")
        response = self.request("GET", self.path, params={"ref": BRANCH})
        if response.status_code == 404 and allow_create:
            self.loaded = True
            return
        if response.status_code != 200:
            raise QueueUnavailable(f"Private queue read failed (HTTP {response.status_code})")
        row = response.json()
        if row.get("type") != "file" or not isinstance(row.get("size"), int) or not 0 < row["size"] <= MAX_BYTES:
            raise QueueUnavailable("Private queue file has an invalid type or size")
        sha = row.get("sha")
        if not isinstance(sha, str) or len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
            raise QueueUnavailable("Private queue file has an invalid object ID")
        if row.get("encoding") != "base64":
            blob = self.request("GET", f"git/blobs/{sha}")
            if blob.status_code != 200:
                raise QueueUnavailable(f"Private queue object read failed (HTTP {blob.status_code})")
            row = blob.json()
        try:
            data = base64.b64decode("".join(row["content"].splitlines()), validate=True)
        except (KeyError, TypeError, ValueError, AttributeError):
            raise QueueUnavailable("Private queue object is invalid") from None
        if not data.startswith(SQLITE_HEADER) or len(data) > MAX_BYTES or self.blob_sha(data) != sha or path.exists():
            raise QueueUnavailable("Private queue bytes do not match the expected object")
        with path.open("xb") as target:
            os.fchmod(target.fileno(), 0o600)
            target.write(data)
        try:
            with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                if db.execute("PRAGMA quick_check").fetchone() != ("ok",):
                    raise QueueUnavailable("SQLite integrity verification failed")
        except sqlite3.Error:
            raise QueueUnavailable("SQLite integrity verification failed") from None
        self.sha, self.loaded = sha, True

    def checkpoint(self, db):
        if not self.loaded or db.in_transaction:
            raise QueueUnavailable("The private queue has no verified committed base")
        # Give every write its own object ID, including two workers reaching the same logical state.
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS queue_checkpoint (id INTEGER PRIMARY KEY CHECK(id=1), nonce TEXT)")
            db.execute("INSERT OR REPLACE INTO queue_checkpoint VALUES (1, ?)", (uuid4().hex,))
        data = db.serialize()
        if len(data) > MAX_BYTES:
            raise QueueUnavailable("The private SQLite queue exceeded its checkpoint limit")
        payload = {"branch": BRANCH, "message": "Checkpoint studio SQLite queue", "content": base64.b64encode(data).decode()}
        if self.sha is not None:
            payload["sha"] = self.sha
        response = self.request("PUT", self.path, json=payload)
        if response.status_code not in {200, 201}:
            raise QueueUnavailable(f"Private queue checkpoint rejected (HTTP {response.status_code})")
        sha = (response.json().get("content") or {}).get("sha")
        if sha != self.blob_sha(data):
            raise QueueUnavailable("Private queue checkpoint could not be verified")
        self.sha = sha
