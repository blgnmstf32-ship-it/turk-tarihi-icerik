import unittest,tempfile,json
from pathlib import Path
from scripts.instagram_publish import safe_public_url,publish

class PublishGateTests(unittest.TestCase):
    def test_private_url_rejected(self):
        self.assertFalse(safe_public_url('http://localhost:3000/a.mp4'))
        self.assertFalse(safe_public_url('file:///tmp/a.mp4'))
    def test_requires_owner_review(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'approval.json';p.write_text(json.dumps({'approved_by_owner':False,'content_reviewed':False}))
            with self.assertRaises(PermissionError):publish('https://example.org/video.mp4','caption',p,False)
    def test_never_publish_default(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'approval.json';p.write_text(json.dumps({'approved_by_owner':True,'content_reviewed':True}))
            self.assertEqual(publish('https://example.org/video.mp4','caption',p,False)['published'],False)


class ApprovedBatchTests(unittest.TestCase):
    def setUp(self):
        from hashlib import sha256
        from scripts import instagram_publish as api
        from unittest.mock import Mock

        self.api = api
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.session = Mock()
        self.client = api.MetaClient("tarih", {
            "IG_PAGE_ID": "110", "IG_USER_ID": "220", "IG_EXPECTED_USERNAME": "example.user",
            "IG_ACCESS_TOKEN": "sandbox-test", "IG_ACCOUNT_TYPE": "BUSINESS",
        }, session=self.session)
        self.sha = sha256(b"story bytes").hexdigest()
        self.item = {"kind": "story_image", "sha256": self.sha,
                     "url": f"https://media.example.com/review/{self.sha}.jpg", "caption": ""}
        self.approval = {"brand": "tarih", "ig_user_id": "220", "approved_by_owner": True, "content_reviewed": True,
                         "expires_at": "2090-01-01T00:00:00Z", "items": [self.item]}
        self.digest = self.save_approval()

    def save_approval(self):
        from hashlib import sha256

        raw = json.dumps(self.approval).encode()
        (self.folder / "approval.json").write_bytes(raw)
        return sha256(raw).hexdigest()

    def responses(self, *objects):
        from unittest.mock import Mock

        self.session.request.side_effect = [Mock(status_code=200, json=Mock(return_value=data)) for data in objects]

    def linked(self, *, handle="example.user", account_id="220"):
        return {"instagram_business_account": {"id": account_id, "username": handle}}

    def quota(self, used=4):
        return {"data": [{"quota_usage": used, "config": {"quota_total": 100}}]}

    def test_account_verification_is_read_only_and_handle_bound(self):
        self.responses(self.linked(), self.quota())
        result = self.client.verify()
        self.assertTrue(result["account_link_verified"])
        self.assertFalse(result["target_handle_active"])
        self.assertEqual(result["available_api_posts"], 96)
        self.assertTrue(all(call.args[0] == "GET" for call in self.session.request.call_args_list))
        self.responses(self.linked(handle="tarihinbilinmeyen_gercekleri"), self.quota())
        self.assertTrue(self.client.verify()["target_handle_active"])
        self.responses(self.linked(handle="tarihinbilinmeyengercekleri"))
        with self.assertRaisesRegex(PermissionError, "unexpected Instagram account or handle"):
            self.client.verify()
        self.responses(self.linked(account_id="221"))
        with self.assertRaises(PermissionError):
            self.client.verify()

    def api_quota_denial(self, *, code=10, message="(#10) Requires instagram_content_publish permission to manage the object"):
        from unittest.mock import Mock

        self.session.request.side_effect = [
            Mock(status_code=200, json=Mock(return_value=self.linked())),
            Mock(status_code=400, json=Mock(return_value={"error": {"code": code, "message": message}})),
        ]

    def test_cli_verify_reports_account_match_with_read_only_token(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch

        self.api_quota_denial()
        result = StringIO()
        with (patch.object(self.api, "MetaClient", return_value=self.client),
              patch.object(self.api.sys, "argv", ["instagram_publish", "verify", "--brand", "tarih"]),
              redirect_stdout(result)):
            self.assertEqual(self.api.main(), 0)
        report = json.loads(result.getvalue())
        self.assertTrue(report["account_link_verified"])
        self.assertIsNone(report["available_api_posts"])
        self.assertEqual(report["publishing_quota_status"], "permission_required")
        self.assertEqual([call.args[0] for call in self.session.request.call_args_list], ["GET", "GET"])

        self.api_quota_denial(code=190, message="Invalid OAuth access token")
        with self.assertRaisesRegex(RuntimeError, "HTTP 400"):
            self.client.verify(allow_missing_quota_permission=True)

    def test_missing_quota_permission_blocks_prepare_and_publish(self):
        from unittest.mock import Mock

        self.api_quota_denial()
        check = Mock()
        out = self.folder / "receipt.json"
        with self.assertRaisesRegex(RuntimeError, "requires content publishing permission"):
            self.api.prepare_batch(self.client, self.approval, self.digest, out, check=check)
        check.assert_not_called()

        self.api_quota_denial()
        receipt = {"brand": "tarih", "account": "220", "approval_sha256": self.digest, "published": False,
                   "containers": [{"id": "350", "sha256": self.sha}]}
        with self.assertRaisesRegex(RuntimeError, "requires content publishing permission"):
            self.api.publish_batch(self.client, self.approval, self.digest, receipt, out, self.api.APPROVE)
        self.assertFalse(out.exists())
        self.assertTrue(all(call.args[0] == "GET" for call in self.session.request.call_args_list))

    def test_cli_verification_reports_numeric_meta_error_without_provider_message(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from unittest.mock import Mock, patch

        self.session.request.return_value = Mock(status_code=400, json=Mock(return_value={
            "error": {"code": 190, "error_subcode": 463, "message": "sensitive-provider-message"},
        }))
        error = StringIO()
        with (patch.object(self.api, "MetaClient", return_value=self.client),
              patch.object(self.api.sys, "argv", ["instagram_publish", "verify", "--brand", "tarih"]),
              redirect_stderr(error)):
            self.assertEqual(self.api.main(), 1)
        self.assertEqual(json.loads(error.getvalue()), {
            "brand": "tarih", "action": "verify", "stage": "page_link", "reason": "api_rejected",
            "http_status": 400, "code": 190, "error_subcode": 463,
        })

    def test_user_secret_verifies_with_get_and_is_reused_by_media_client(self):
        client = self.api.MetaClient("tarih", {
            "IG_PAGE_ID": "110", "IG_USER_ID": "220", "IG_EXPECTED_USERNAME": "example.user",
            "IG_ACCESS_TOKEN": "mock-page-token", "IG_FACEBOOK_USER_TOKEN": "mock-user-token",
        }, session=self.session)
        required = ["instagram_basic", "instagram_content_publish", "pages_read_engagement"]
        self.responses(self.linked(), {"data": [
            {"permission": scope, "status": "granted"} for scope in required
        ]}, self.quota(), {"id": "351"})
        result = client.verify()
        self.assertEqual(result["verification_credential"], "facebook_user_secret")
        self.assertEqual(result["granted_verification_scopes"], sorted(required))
        for call in self.session.request.call_args_list:
            self.assertEqual(call.args[0], "GET")
            self.assertTrue(call.args[1].startswith(self.api.META_UNIFIED + "/"))
            self.assertEqual(call.kwargs["headers"]["Authorization"], "Bearer mock-user-token")
        client.create(self.item)
        self.assertEqual(self.session.request.call_args.kwargs["headers"]["Authorization"], "Bearer mock-user-token")

    def unified_client(self):
        return self.api.MetaClient("bakim", {
            "IG_AUTH_MODE": "unified", "IG_BUSINESS_ID": "330", "IG_USER_ID": "220",
            "IG_EXPECTED_USERNAME": "example.user", "IG_ACCESS_TOKEN": "sandbox-token",
        }, session=self.session)

    def test_unified_verifies_no_page_with_derived_portfolio_and_account(self):
        client = self.unified_client()
        self.responses({"client_business_id": "330"},
                       {"data": [{"id": "221", "username": "other"}, {"id": "220", "username": "example.user"}]},
                       self.quota())
        result = client.verify()
        self.assertEqual(result["auth_mode"], "unified")
        self.assertEqual(result["available_api_posts"], 96)
        self.assertEqual([call.args for call in self.session.request.call_args_list], [
            ("GET", self.api.META_UNIFIED + "/me"),
            ("GET", self.api.META_UNIFIED + "/me/assigned_instagram_accounts"),
            ("GET", self.api.META_UNIFIED + "/220/content_publishing_limit"),
        ])

    def test_unified_wrong_portfolio_does_not_read_assets_or_publish(self):
        client = self.unified_client()
        self.responses({"client_business_id": "331"})
        with self.assertRaisesRegex(PermissionError, "portfolio"):
            client.verify()
        self.session.request.assert_called_once()

    def test_unified_does_not_accept_matching_username_on_another_account(self):
        client = self.unified_client()
        self.responses({"client_business_id": "330"},
                       {"data": [{"id": "221", "username": "example.user"}]})
        with self.assertRaisesRegex(PermissionError, "unexpected Instagram account"):
            client.verify()
        self.assertEqual(self.session.request.call_count, 2)

    def test_approval_binds_digest_media_host_account_and_expiry(self):
        path = self.folder / "approval.json"
        self.assertEqual(self.api.load_approval(path, self.digest, "tarih", "media.example.com"), self.approval)
        for digest, brand, host in (("0"*64, "tarih", "media.example.com"),
                                    (self.digest, "tarih", "unrelated.example.com"),
                                    (self.digest, "bakim", "media.example.com")):
            with self.assertRaises((PermissionError, ValueError)):
                self.api.load_approval(path, digest, brand, host)
        self.approval["expires_at"] = "2020-01-01T00:00:00Z"
        expired = self.save_approval()
        with self.assertRaises(PermissionError):
            self.api.load_approval(path, expired, "tarih", "media.example.com")

    def test_story_prepare_and_publish_same_container_can_resume(self):
        from unittest.mock import Mock

        self.responses(self.linked(), self.quota(), {"id": "350"})
        check = Mock()
        receipt = self.api.prepare_batch(self.client, self.approval, self.digest, self.folder / "prepare.json", check=check)
        self.assertFalse(receipt["published"])
        check.assert_called_once_with(self.item)
        create = self.session.request.call_args
        self.assertTrue(create.args[1].endswith("/220/media"))
        self.assertEqual(create.kwargs["data"], {"media_type": "STORIES", "image_url": self.item["url"]})
        self.responses(self.linked(), self.quota(), {"status_code": "FINISHED"}, {"id": "480"})
        out = self.folder / "posted.json"
        result = self.api.publish_batch(self.client, self.approval, self.digest, receipt, out, self.api.APPROVE)
        self.assertTrue(result["complete"])
        self.assertEqual(self.session.request.call_args.kwargs["data"], {"creation_id": "350"})
        self.assertEqual(json.loads(out.read_text())["results"][0]["media_id"], "480")
        self.session.reset_mock()
        self.responses(self.linked(), self.quota(100), {"status_code": "PUBLISHED"})
        self.api.publish_batch(self.client, self.approval, self.digest, receipt, out, self.api.APPROVE)
        self.assertTrue(all(call.args[0] == "GET" for call in self.session.request.call_args_list))
        self.assertEqual(json.loads(out.read_text())["results"][0]["status"], "previously_published")

    def test_unconfirmed_wrong_review_and_non_business_stories_stop_before_network(self):
        self.client.account_type = "CREATOR"
        receipt = {"brand": "tarih", "account": "220", "approval_sha256": self.digest, "published": False,
                   "containers": [{"id": "350", "sha256": self.sha}]}
        with self.assertRaises(PermissionError):
            self.api.publish_batch(self.client, self.approval, self.digest, receipt, self.folder / "out.json", "")
        with self.assertRaises(PermissionError):
            self.api.publish_batch(self.client, self.approval, "0"*64, receipt, self.folder / "out.json", self.api.APPROVE)
        with self.assertRaises(PermissionError):
            self.api.prepare_batch(self.client, self.approval, self.digest, self.folder / "out.json")
        self.session.request.assert_not_called()

    def test_reel_and_story_video_parameters(self):
        url = "https://media.example.com/reel.mp4"
        for kind, expected in (("reel", {"media_type": "REELS", "video_url": url, "caption": "review"}),
                               ("story_video", {"media_type": "STORIES", "video_url": url})):
            self.responses({"id": "351"})
            self.client.create({"kind": kind, "url": url, "caption": "review"})
            self.assertEqual(self.session.request.call_args.kwargs["data"], expected)

    def test_media_download_rejects_changed_bytes(self):
        from unittest.mock import MagicMock, Mock

        response = MagicMock(status_code=200, headers={"Content-Type": "image/jpeg"})
        response.iter_content.return_value = [b"other bytes"]
        requester = Mock(get=Mock(return_value=response))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.api.check_media(self.item, requester=requester)
        response.iter_content.return_value = [b"story bytes"]
        self.api.check_media(self.item, requester=requester)
        self.assertFalse(requester.get.call_args.kwargs["allow_redirects"])
