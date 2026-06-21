# PropertyPeek 2.0

This repository is the GitHub issue target for the PropertyPeek Slack Agent Team control plane.

The live project source of truth remains:

- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml`
- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md`

## Slack Agent Issue Bridge

The Slack Agent Team queues issue requests into `.github/slack-agent-issues/*.json`.
The GitHub Actions workflow in `.github/workflows/slack-agent-issue-bridge.yml`
turns each queued request into a GitHub issue using the repository `GITHUB_TOKEN`.

