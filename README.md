# ETA-MES issue map

Public dependency map: https://aledinn.github.io/eta-mes-issue-map/

Green = closed. Yellow = assigned and open. Orange = unassigned and open with no open recorded prerequisites. Red = unassigned and blocked. External approvals/access can still block an orange issue. Arrows run from prerequisite to dependent. Drag the graph with the mouse to pan; native scrolling, touch scrolling and keyboard navigation remain available. Filter by assignee or status; click a card to highlight its chain, or its underlined heading to open the issue.

This website intentionally publishes issue titles, states, assignee usernames and dependency links from `Aledinn/eta-mes`. The source repository remains private. Issue links still require source-repository access. Issue bodies are processed temporarily only to extract explicit Depends on links; bodies, comments, credentials and project documents are not published.

## Automatic refresh

The Pages workflow refreshes from GitHub approximately every 30 minutes, on pushes to main and on manual runs. Scheduled runs may be delayed by GitHub. It uses issue status and assignees, not Project board status. Public-repository schedules can be disabled by GitHub after 60 days without activity.

Set the repository Actions secret **SOURCE_ISSUES_TOKEN** to a fine-grained personal access token:

- Resource owner: Aledinn.
- Repository access: only the private `eta-mes` repository.
- Repository permission: **Issues: Read-only** (Metadata read is included).
- Choose an appropriate expiry and renew the secret before it expires.

No Project access, write permissions or broad account token are needed. Never commit the token or put it in the website. The workflow's built-in token publishes the Pages site separately.

With no source token, a push publishes the checked-in dated initial snapshot; scheduled/manual refresh fails explicitly and leaves the previous deployment intact. Configure the secret, then run **Refresh and publish issue map** from Actions to activate refresh. The page shows the timestamp of its last successful source fetch. GitHub does not trigger workflows here when a different repository changes; polling discovers those updates.

## Local development

Run `python -m unittest discover -s tests`, then `python scripts/build.py`. Open `public/index.html`. Python standard library only; no external JavaScript, runtime GitHub token or browser API calls.

To refresh locally, use authenticated `gh issue list --repo Aledinn/eta-mes --state all --limit 1000 --json number,title,state,assignees,blockedBy,body` and save its output to a temporary file outside this repository. Run `python scripts/build.py --input PATH_TO_TEMP_FILE`. Do not commit the raw response. Production artifacts contain only the map metadata.
