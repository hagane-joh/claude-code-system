#!/usr/bin/env python3
"""
Notionタスクテーブルから次回着手が今日以前のタスク（Assignee=Joh Hagane）を取得し、
Slackに通知するスクリプト。100件ずつバッチ処理。

使い方:
  export NOTION_TOKEN="ntn_xxx..."
  export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/xxx"
  python3 notion_slack_notify.py
"""

import os
import sys
import json
import urllib.request
import urllib.error
from datetime import date

# ── 設定 ──────────────────────────────────────────────
NOTION_TOKEN    = os.environ.get("NOTION_TOKEN", "")
SLACK_WEBHOOK   = os.environ.get("SLACK_WEBHOOK_URL", "")
DATABASE_ID     = "41e6c1f0-0a8b-405a-95d7-e94939fcccc9"  # TRANS ALL DATABASE
ASSIGNEE_ID     = "66abda93-3ad9-46bb-bfda-d827d9a44ab8"  # Joh Hagane
TODAY           = date.today().isoformat()
BATCH_SIZE      = 100  # Notion API最大値
# ──────────────────────────────────────────────────────

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}


def notion_request(method: str, path: str, body: dict | None = None) -> dict:
    url = f"https://api.notion.com/v1{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, headers=NOTION_HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err = json.loads(e.read())
        print(f"❌ Notion API error: {err.get('code')} - {err.get('message')}", file=sys.stderr)
        sys.exit(1)


def fetch_all_tasks() -> list[dict]:
    """次回着手≤今日 & Assignee=Hagane & Status≠Done/Fail のタスクを全件取得"""
    filter_body = {
        "filter": {
            "and": [
                {
                    "property": "Assignee",
                    "people": {"contains": ASSIGNEE_ID},
                },
                {
                    "property": "次回着手",
                    "date": {"on_or_before": TODAY},
                },
                {
                    "or": [
                        {"property": "Status", "status": {"equals": "planned"}},
                        {"property": "Status", "status": {"equals": "In progress"}},
                        {"property": "Status", "status": {"equals": "Running"}},
                    ]
                },
            ]
        },
        "sorts": [{"property": "次回着手", "direction": "ascending"}],
        "page_size": BATCH_SIZE,
    }

    all_tasks = []
    start_cursor = None
    batch_num = 0

    while True:
        batch_num += 1
        if start_cursor:
            filter_body["start_cursor"] = start_cursor

        data = notion_request("POST", f"/databases/{DATABASE_ID}/query", filter_body)
        results = data.get("results", [])
        all_tasks.extend(results)
        print(f"  バッチ {batch_num}: {len(results)}件取得 (累計 {len(all_tasks)}件)")

        if not data.get("has_more"):
            break
        start_cursor = data.get("next_cursor")

    return all_tasks


def extract_info(page: dict) -> dict:
    props = page.get("properties", {})

    title_blocks = props.get("名称", {}).get("title", [])
    title = "".join(b.get("plain_text", "") for b in title_blocks) or "(無題)"

    status = props.get("Status", {}).get("status", {}).get("name", "")

    ns_date = props.get("次回着手", {}).get("date") or {}
    next_start = ns_date.get("start")

    due_date_obj = props.get("Due", {}).get("date") or {}
    due = due_date_obj.get("start")

    return {
        "title": title,
        "status": status,
        "next_start": next_start,
        "due": due,
        "url": page.get("url", ""),
    }


TASKS_PER_MESSAGE = 40  # Slack block上限(50)に余裕を持たせた値


def build_header_blocks(total: int) -> list[dict]:
    return [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"📋 次回着手が今日以前のタスク — {TODAY}  ({total}件)",
            },
        },
        {"type": "divider"},
    ]


def build_task_blocks(tasks: list[dict], page: int, total_pages: int) -> list[dict]:
    blocks: list[dict] = []
    if total_pages > 1:
        blocks.append({
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"*ページ {page}/{total_pages}*"}],
        })

    for t in tasks:
        ns  = t["next_start"] or "未設定"
        due = t["due"] or "—"
        text = f"*<{t['url']}|{t['title']}>*\n次回着手: `{ns}`　Status: `{t['status']}`　Due: `{due}`"
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})

    return blocks


def post_to_slack(payload: dict) -> None:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        SLACK_WEBHOOK,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode()
            if body != "ok":
                print(f"⚠️ Slack応答: {body}")
    except urllib.error.HTTPError as e:
        print(f"❌ Slack送信エラー: {e.read().decode()}", file=sys.stderr)
        sys.exit(1)


def send_slack(tasks: list[dict]) -> None:
    chunks = [tasks[i:i + TASKS_PER_MESSAGE] for i in range(0, len(tasks), TASKS_PER_MESSAGE)]
    total_pages = len(chunks)

    # 1通目：ヘッダー
    post_to_slack({"blocks": build_header_blocks(len(tasks))})

    # タスクを分割送信
    for i, chunk in enumerate(chunks, 1):
        blocks = build_task_blocks(chunk, i, total_pages)
        post_to_slack({"blocks": blocks})
        print(f"  メッセージ {i}/{total_pages} 送信完了 ({len(chunk)}件)")

    print(f"✅ Slack通知を送信しました（計{total_pages + 1}メッセージ）")


def main() -> None:
    if not NOTION_TOKEN:
        print("❌ NOTION_TOKEN が設定されていません", file=sys.stderr)
        sys.exit(1)
    if not SLACK_WEBHOOK:
        print("❌ SLACK_WEBHOOK_URL が設定されていません", file=sys.stderr)
        sys.exit(1)

    print(f"🔍 タスク取得開始 (基準日: {TODAY})")
    raw = fetch_all_tasks()
    tasks = [extract_info(p) for p in raw]
    print(f"✅ 対象タスク: {len(tasks)}件")

    if not tasks:
        print("該当タスクなし。通知をスキップします。")
        return

    send_slack(tasks)


if __name__ == "__main__":
    main()
