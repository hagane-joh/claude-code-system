#!/usr/bin/env python3
"""
次回着手≤今日 & Assignee=Joh Hagane & Status∈{planned,In progress,Running}
のタスクを全件取得してJSONで出力する。
"""

import os
import json
import urllib.request
import urllib.error
from datetime import date, datetime, timezone

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID  = "41e6c1f0-0a8b-405a-95d7-e94939fcccc9"
ASSIGNEE_ID  = "66abda93-3ad9-46bb-bfda-d827d9a44ab8"
TODAY        = date.today().isoformat()

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}


def notion_post(path, body):
    url  = f"https://api.notion.com/v1{path}"
    data = json.dumps(body).encode()
    req  = urllib.request.Request(url, data=data, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def fetch_all():
    payload = {
        "filter": {
            "and": [
                {"property": "Assignee", "people": {"contains": ASSIGNEE_ID}},
                {"property": "次回着手", "date": {"on_or_before": TODAY}},
                {"or": [
                    {"property": "Status", "status": {"equals": "planned"}},
                    {"property": "Status", "status": {"equals": "In progress"}},
                    {"property": "Status", "status": {"equals": "Running"}},
                ]},
            ]
        },
        "sorts": [{"property": "次回着手", "direction": "ascending"}],
        "page_size": 100,
    }

    tasks, cursor = [], None
    while True:
        if cursor:
            payload["start_cursor"] = cursor
        data   = notion_post(f"/databases/{DATABASE_ID}/query", payload)
        tasks += data.get("results", [])
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return tasks


def days_ago(iso_str):
    dt  = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    return (now - dt).days


def extract(page):
    p   = page["properties"]
    title_blocks = p.get("名称", {}).get("title", [])
    title = "".join(b.get("plain_text", "") for b in title_blocks) or "(無題)"
    status    = p.get("Status", {}).get("status", {}).get("name", "")
    ns_date   = (p.get("次回着手", {}).get("date") or {}).get("start")
    due_date  = (p.get("Due", {}).get("date") or {}).get("start")
    edited    = page.get("last_edited_time", "")
    return {
        "id":         page["id"],
        "title":      title,
        "status":     status,
        "next_start": ns_date,
        "due":        due_date,
        "url":        page.get("url", ""),
        "days_since_edit": days_ago(edited) if edited else 0,
    }


if __name__ == "__main__":
    tasks = [extract(p) for p in fetch_all()]
    print(json.dumps(tasks, ensure_ascii=False, indent=2))
