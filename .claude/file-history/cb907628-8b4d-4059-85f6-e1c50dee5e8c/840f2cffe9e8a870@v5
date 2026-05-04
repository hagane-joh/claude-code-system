---
name: notion-slack-notify
description: >
  毎朝のNotionタスクトリアージスキル。次回着手が今日以前のタスクをSlackに通知し、
  今日やることを選び、リスケ・新規タスク追加・要件定義・進捗記録まで一気に行う。
  「Slackに通知して」「タスク通知」「朝のトリアージ」「今日のタスクを整理」などを言ったときに使用する。
---

## 概要

以下の5ステップを順番にインタラクティブに進める。ユーザーが「スキップ」と言ったら次へ。

| ステップ | 内容 |
|---------|------|
| 0 | Slackに通知（自動） |
| 1 | 今日やるタスクを選択 → 残りをリスケ |
| 2 | 新規タスク追加 |
| 3 | 今日のタスクの要件定義チェック |
| 4 | In progress継続タスクの進捗確認 |

---

## 共通設定

```
NOTION_TOKEN: /Users/johhag/.claude/skills/notion-slack-notify/.env の NOTION_TOKEN
DATABASE_ID: 41e6c1f0-0a8b-405a-95d7-e94939fcccc9
ASSIGNEE_ID: 66abda93-3ad9-46bb-bfda-d827d9a44ab8
TODAY: システムの現在日付（date +%Y-%m-%d）
```

すべてのNotion REST API呼び出しに以下を付ける：
```
Authorization: Bearer {NOTION_TOKEN}
Notion-Version: 2022-06-28
Content-Type: application/json
```

---

## ステップ 0：Slack通知（自動）

```bash
set -a
source /Users/johhag/.claude/skills/notion-slack-notify/.env
set +a
python3 /Users/johhag/scripts/notion_slack_notify.py
```

完了したら「📨 Slack通知送信完了（N件）」と表示してステップ1へ。

---

## ステップ 1：今日のタスク選択とリスケ

### 1-1. タスク取得

以下のPythonスクリプトで対象タスクを全件取得する：

```bash
set -a; source /Users/johhag/.claude/skills/notion-slack-notify/.env; set +a
python3 /Users/johhag/.claude/skills/notion-slack-notify/fetch_tasks.py
```

### 1-2. 表形式で表示してユーザーに選択させる

```
**ステップ 1/5：今日やるタスクを選んでください**

| # | タスク名 | Status | 次回着手 | Due |
|---|---------|--------|---------|-----|
| 1 | ○○の実装 | In progress | 2026-04-15 | 4/26 |
| 2 | △△の資料 | planned | 2026-04-18 | — |
...

今日やるものを番号で教えてください（例：1, 3）
```

### 1-3. 選ばれなかったタスクをリスケ

選ばれなかったタスクに対して、タスク名・Due から適切な次回着手日を提案する。
**必ず番号を付け、提案する次回着手日の昇順に並べて表示すること**（ユーザーが「3番を4/25に」のように指定できるようにする）：

```
以下のタスクを後日に変更します。修正があれば番号で教えてください：

| # | タスク名 | 提案: 次回着手 | 根拠 |
|---|---------|-------------|------|
| 1 | △△の資料 | 2026-04-21 | Due: 4/25 のため近日 |
| 2 | □□の確認 | 2026-04-28 | 急ぎではないため |

変更があれば「3番を4/25に」のように教えてください。なければそのまま一括更新します。
```

確認後、REST APIで更新（1件あたり）：

```bash
curl -s -X PATCH "https://api.notion.com/v1/pages/{PAGE_ID}" \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{"properties": {"次回着手": {"date": {"start": "YYYY-MM-DD"}}}}'
```

---

## ステップ 2：新規タスク追加

```
**ステップ 2/5：新しいタスクを追加しますか？**
追加したいタスクがあればタスク名と概要を教えてください。なければ「なし」でスキップ。
```

タスクが挙がった場合は `notion-task-define` スキルの手順に従い、
プロパティをヒアリング → 以下のAPIで作成する：

```bash
curl -s -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"database_id": "41e6c1f0-0a8b-405a-95d7-e94939fcccc9"},
    "properties": {
      "名称": {"title": [{"text": {"content": "タスク名"}}]},
      "Status": {"status": {"name": "planned"}},
      "Assignee": {"people": [{"id": "66abda93-3ad9-46bb-bfda-d827d9a44ab8"}]},
      "次回着手": {"date": {"start": "YYYY-MM-DD"}},
      "Routine": {"select": {"name": "Spot"}},
      "タスク種別": {"select": {"name": "Task"}}
    }
  }'
```

---

## ステップ 3：要件定義チェック

今日やると選んだタスクについて、ページ本文に `## GOAL` が存在するかチェック：

```bash
curl -s "https://api.notion.com/v1/blocks/{PAGE_ID}/children?page_size=50" \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28"
```

レスポンスのブロック一覧を確認し、`heading_2` タイプで `GOAL` というテキストを含むブロックが存在しない場合、要件定義なしと判断する。

**要件定義なしのタスクがある場合：**

```
**ステップ 3/5：以下のタスクは要件定義がありません**
⚠️ タスク名A
⚠️ タスク名B

要件を定義しますか？（する / スキップ）
```

「する」と言われたらタスクを1件ずつ対話的にヒアリングし、以下のテンプレートをページに追記：

```bash
curl -s -X PATCH "https://api.notion.com/v1/blocks/{PAGE_ID}/children" \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{
    "children": [
      {"type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": "GOAL"}}]}},
      {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": "{達成基準}"}}]}},
      {"type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": "ToDo"}}]}},
      {"type": "to_do", "to_do": {"rich_text": [{"text": {"content": "{ステップ}"}}], "checked": false}},
      {"type": "to_do", "to_do": {"rich_text": [{"text": {"content": "Owner Check"}}], "checked": false}},
      {"type": "to_do", "to_do": {"rich_text": [{"text": {"content": "Done"}}], "checked": false}},
      {"type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": "Work Log"}}]}},
      {"type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": "関連ドキュメント"}}]}},
      {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": "（関連URLがあれば）"}}]}}
    ]
  }'
```

---

## ステップ 4：In progress継続タスクの進捗確認

ステップ1で取得したタスクのうち、Status = `In progress` かつ `last_edited_time` が3日以上前のものを対象にする。

```
**ステップ 4/5：しばらく In progress のタスクです。進捗を教えてください**

| タスク名 | 最終更新 | Due |
|---------|---------|-----|
| ○○の実装 | 2026-04-10（9日前） | 4/26 |

各タスクについて「一言」で進捗を教えてください。なければ「なし」。
```

進捗が述べられたタスクについて：

1. ページ本文のブロック一覧を取得し、`Work Log` という heading_2 ブロックのIDを特定
2. そのブロックの直後に bulleted_list_item を追加：

```bash
# Work Logブロックの次に追記（after パラメータで位置指定）
curl -s -X PATCH "https://api.notion.com/v1/blocks/{PAGE_ID}/children" \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{
    "after": "{WORK_LOG_BLOCK_ID}",
    "children": [{
      "type": "bulleted_list_item",
      "bulleted_list_item": {
        "rich_text": [{"type": "text", "text": {"content": "2026-04-19：進捗の一言"}}]
      }
    }]
  }'
```

Work Logブロックが見つからない場合はページ末尾に追記する。

---

## 完了

全ステップ終了後：

```
✅ 朝のトリアージ完了！

今日のフォーカス：
1. ○○の実装
2. △△の資料作成
```

今日のフォーカスタスクの Status が `planned` の場合、`In progress` への変更を提案する（強制しない）。
