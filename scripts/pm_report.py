#!/usr/bin/env python3
"""Daily PM report: WBS → Slack."""

import sys, os, json
import urllib.request
from datetime import date
sys.path.insert(0, os.path.dirname(__file__))
from pm_sheets import connect, get_wbs_tasks, days_until, ALERT_STATUSES, ACTIVE_STATUSES

def main():
    webhook = None
    for line in open(os.path.expanduser("~/.env")):
        if line.startswith("SLACK_WEBHOOK_URL="):
            webhook = line.strip().split("=", 1)[1]
    if not webhook:
        print("SLACK_WEBHOOK_URL未設定"); sys.exit(1)

    sh = connect()
    tasks = get_wbs_tasks(sh)
    today = date.today()

    # 遅延中タスク
    delayed = [t for t in tasks if t["status"] == "遅延中"]

    # 期限が7日以内（完了以外）
    due_soon = [
        t for t in tasks
        if t["status"] not in ("完了", "延期")
        and t["deadline"]
        and days_until(t["deadline"]) is not None
        and 0 <= days_until(t["deadline"]) <= 7
    ]

    # 今日が次回確認日のタスク
    check_today = [
        t for t in tasks
        if t["next_check"]
        and days_until(t["next_check"]) == 0
        and t["status"] not in ("完了", "延期")
    ]

    # ステータス集計
    status_count = {}
    for t in tasks:
        status_count[t["status"]] = status_count.get(t["status"], 0) + 1

    blocks = [
        {"type": "header", "text": {"type": "plain_text", "text": f":bar_chart: PMデイリーレポート {today.strftime('%m/%d')}", "emoji": True}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text":
            " | ".join([f"{s}: *{c}件*" for s, c in sorted(status_count.items()) if s in ACTIVE_STATUSES])
        }]},
        {"type": "divider"},
    ]

    # 遅延中
    if delayed:
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f":red_circle: *遅延中 ({len(delayed)}件)*"}})
        for t in delayed[:5]:
            person = f"  :bust_in_silhouette: {t['person']}" if t['person'] else ""
            deadline = f"  締切: {t['deadline']}" if t['deadline'] else ""
            blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f"• *{t['task']}*{deadline}{person}"}})
        blocks.append({"type": "divider"})

    # 期限7日以内
    if due_soon:
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f":yellow_circle: *期限7日以内 ({len(due_soon)}件)*"}})
        for t in sorted(due_soon, key=lambda x: days_until(x["deadline"]) or 99)[:5]:
            d = days_until(t["deadline"])
            urgency = ":red_circle: *今日*" if d == 0 else (f":yellow_circle: {d}日後" if d <= 3 else f":large_green_circle: {d}日後")
            person = f"  :bust_in_silhouette: {t['person']}" if t['person'] else ""
            blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f"• *{t['task']}*  {urgency} ({t['deadline']}){person}"}})
        blocks.append({"type": "divider"})

    # 今日確認
    if check_today:
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f":eyes: *今日確認 ({len(check_today)}件)*"}})
        for t in check_today[:5]:
            person = f"  :bust_in_silhouette: {t['person']}" if t['person'] else ""
            blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f"• *{t['task']}*  [{t['status']}]{person}"}})

    if not delayed and not due_soon and not check_today:
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": ":white_check_mark: 遅延・期限間近のタスクはありません"}})

    payload = json.dumps({"blocks": blocks}).encode()
    req = urllib.request.Request(webhook, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        result = r.read().decode()
    print("Slack送信:", "成功" if result == "ok" else result)

if __name__ == "__main__":
    main()
