from __future__ import annotations

import hashlib
import hmac
import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from slack_agent_team.slack_support import verify_slack_signature


class SlackSigningTests(unittest.TestCase):
    def test_valid_signature_is_accepted(self) -> None:
        secret = "topsecret"
        body = b'{"type":"url_verification","challenge":"abc"}'
        timestamp = str(int(time.time()))
        basestring = f"v0:{timestamp}:{body.decode('utf-8')}".encode("utf-8")
        signature = "v0=" + hmac.new(
            secret.encode("utf-8"),
            basestring,
            hashlib.sha256,
        ).hexdigest()
        self.assertTrue(
            verify_slack_signature(
                signing_secret=secret,
                timestamp=timestamp,
                body=body,
                signature=signature,
            )
        )

    def test_invalid_signature_is_rejected(self) -> None:
        self.assertFalse(
            verify_slack_signature(
                signing_secret="topsecret",
                timestamp=str(int(time.time())),
                body=b"{}",
                signature="v0=bad",
            )
        )


if __name__ == "__main__":
    unittest.main()
