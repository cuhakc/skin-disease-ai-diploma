"""Create the readiness-stage tasks in YouTrack project DIP and set team members' full names.

Requires a YouTrack *permanent token* of an administrator (Profile -> Account Security ->
New token, scope "YouTrack" and "Hub"). The token is read from the environment, never from the repo.

    export YOUTRACK_URL=https://cuhakc.youtrack.cloud
    export YOUTRACK_TOKEN=perm:...            # do not commit
    python docs/youtrack/import_to_youtrack.py --dry-run   # show what would happen
    python docs/youtrack/import_to_youtrack.py             # create issues

The script is idempotent: an issue whose summary already exists in DIP is skipped.
Field names are read from the project, so "State"/"Priority"/"Due Date"/"Assignee"
are set only if the project has them; state names are mapped to what exists.
Only the Python standard library is used.
"""

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEAM = {  # YouTrack login -> full name shown in the tracker
    "admin": "Sultan Agibaev",
    "thefraze2007": "Arman Myrzakeldy Uly",
    "240733": "Almukhammed",
}
STATE_CANDIDATES = {
    "Done": ["Done", "Fixed", "Verified", "Closed", "Resolved"],
    "Open": ["Open", "To Do", "Submitted", "Backlog", "New"],
}


class YT:
    def __init__(self, base: str, token: str, dry: bool):
        self.base, self.token, self.dry = base.rstrip("/"), token, dry

    def call(self, method: str, path: str, body=None, write=False):
        if write and self.dry:
            print(f"[dry-run] {method} {path} {json.dumps(body, ensure_ascii=False)[:200]}")
            return {}
        req = urllib.request.Request(self.base + path, method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {self.token}",
                                              "Accept": "application/json",
                                              "Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--project", default="DIP")
    ap.add_argument("--csv", type=Path, default=HERE / "DIP-tasks-readiness.csv")
    args = ap.parse_args()
    base, token = os.environ.get("YOUTRACK_URL"), os.environ.get("YOUTRACK_TOKEN")
    if not base or not token:
        sys.exit("Set YOUTRACK_URL and YOUTRACK_TOKEN")
    yt = YT(base, token, args.dry_run)

    # 1. Full names of team members (Hub users).
    for login, name in TEAM.items():
        try:
            q = urllib.parse.quote(f"login:{login}")
            found = yt.call("GET", f"/hub/api/rest/users?query={q}&fields=id,login,name").get("users", [])
            if not found:
                print(f"user {login}: not found")
                continue
            user = found[0]
            if user.get("name") != name:
                yt.call("POST", f"/hub/api/rest/users/{user['id']}", {"name": name}, write=True)
                print(f"user {login}: name -> {name}")
        except urllib.error.HTTPError as exc:  # non-admin token: skip names, still create issues
            print(f"user {login}: cannot set name ({exc.code}); set it in Administration -> Users")

    # 2. Project and its fields.
    projects = yt.call("GET", "/api/admin/projects?fields=id,shortName&$top=500")
    project = next((p for p in projects if p["shortName"] == args.project), None)
    if not project:
        sys.exit(f"project {args.project} not found")
    fields = yt.call("GET", f"/api/admin/projects/{project['id']}/customFields"
                            "?fields=field(name),$type,bundle(values(name))&$top=100")
    by_name = {f["field"]["name"]: f for f in fields}

    def bundle_values(name):
        return [v["name"] for v in (by_name.get(name, {}).get("bundle") or {}).get("values", [])]

    existing = {i["summary"] for i in yt.call(
        "GET", f"/api/issues?query={urllib.parse.quote('project: ' + args.project)}&fields=summary&$top=1000")}

    # 3. Issues.
    with open(args.csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        summary = f"{row['Summary']}"
        if summary in existing:
            print(f"skip (exists): {summary}")
            continue
        custom = []
        if "Assignee" in by_name:
            custom.append({"name": "Assignee", "$type": "SingleUserIssueCustomField",
                           "value": {"login": row["Assignee"]}})
        if "Priority" in by_name and row["Priority"] in bundle_values("Priority"):
            custom.append({"name": "Priority", "$type": "SingleEnumIssueCustomField",
                           "value": {"name": row["Priority"]}})
        if "Due Date" in by_name:
            ts = datetime.strptime(row["Due Date"], "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc)
            custom.append({"name": "Due Date", "$type": "DateIssueCustomField",
                           "value": int(ts.timestamp() * 1000)})
        state_field = "State" if "State" in by_name else ("Stage" if "Stage" in by_name else None)
        if state_field:
            options = bundle_values(state_field)
            match = next((s for s in STATE_CANDIDATES[row["State"]] if s in options), None)
            if match:
                ftype = "StateIssueCustomField" if state_field == "State" else "SingleEnumIssueCustomField"
                custom.append({"name": state_field, "$type": ftype, "value": {"name": match}})
        body = {"project": {"id": project["id"]}, "summary": summary,
                "description": row["Description"] + f"\n\nPlanned ID in repository docs: {row['Issue Id']}",
                "customFields": custom}
        created = yt.call("POST", "/api/issues?fields=idReadable", body, write=True)
        print(f"created {created.get('idReadable', '(dry-run)')}: {summary}  [planned {row['Issue Id']}]")


if __name__ == "__main__":
    main()
