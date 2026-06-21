$ErrorActionPreference = 'Stop'

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script = @'
from __future__ import annotations

import hashlib
import hmac
import json
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

root = Path.cwd()
values = {}
for raw in (root / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in raw and not raw.strip().startswith("#"):
        key, value = raw.split("=", 1)
        values[key.strip()] = value.strip()

secret = values.get("SLACK_SIGNING_SECRET")
base_url = (values.get("PUBLIC_BASE_URL") or "").rstrip("/")
if not secret:
    raise SystemExit("SLACK_SIGNING_SECRET is missing from .env")
if not base_url:
    raise SystemExit("PUBLIC_BASE_URL is missing from .env")

context = ssl._create_unverified_context()


def signed_headers(body: bytes, content_type: str) -> dict[str, str]:
    timestamp = str(int(time.time()))
    signature = "v0=" + hmac.new(
        secret.encode("utf-8"),
        f"v0:{timestamp}:".encode("utf-8") + body,
        hashlib.sha256,
    ).hexdigest()
    return {
        "Content-Type": content_type,
        "X-Slack-Request-Timestamp": timestamp,
        "X-Slack-Signature": signature,
        "User-Agent": "Slackbot 1.0 (+https://api.slack.com/robots)",
    }


def post(url: str, body: bytes, headers: dict[str, str]) -> tuple[int | None, str]:
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=20, context=context) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001
        return None, f"{type(exc).__name__}: {exc}"


event_body = json.dumps(
    {"type": "url_verification", "challenge": "signed-smoke-test"}
).encode("utf-8")
command_body = urllib.parse.urlencode(
    {
        "command": "/agent",
        "text": "status",
        "channel_id": "CSMOKE",
        "user_id": "USMOKE",
    }
).encode("utf-8")

checks = [
    ("app events", "http://127.0.0.1:8088/slack/events", event_body, "application/json", "signed-smoke-test"),
    ("caddy events", "https://localhost:8080/slack/events", event_body, "application/json", "signed-smoke-test"),
    ("public events", f"{base_url}/slack/events", event_body, "application/json", "signed-smoke-test"),
    ("app command", "http://127.0.0.1:8088/slack/commands", command_body, "application/x-www-form-urlencoded", "response_type"),
    ("caddy command", "https://localhost:8080/slack/commands", command_body, "application/x-www-form-urlencoded", "response_type"),
    ("public command", f"{base_url}/slack/commands", command_body, "application/x-www-form-urlencoded", "response_type"),
]

failed = False
for name, url, body, content_type, expected in checks:
    status, payload = post(url, body, signed_headers(body, content_type))
    ok = status == 200 and expected in payload
    print(f"{name}: {'ok' if ok else 'failed'} status={status} sample={payload[:80]!r}")
    failed = failed or not ok

if failed:
    sys.exit(1)
'@

Push-Location $projectRoot
try {
    $script | python -
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
