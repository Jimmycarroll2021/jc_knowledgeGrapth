from __future__ import annotations

import os
import sys
from pathlib import Path
from wsgiref.simple_server import make_server


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from slack_agent_team.app import create_app  # noqa: E402
from slack_agent_team.settings import Settings  # noqa: E402


def main() -> None:
    os.chdir(PROJECT_ROOT)
    settings = Settings.from_env(PROJECT_ROOT)
    app = create_app(settings)
    with make_server(settings.app_host, settings.app_port, app) as server:
        print(
            f"Slack Agent Team listening on http://{settings.app_host}:{settings.app_port}"
        )
        server.serve_forever()


if __name__ == "__main__":
    main()
