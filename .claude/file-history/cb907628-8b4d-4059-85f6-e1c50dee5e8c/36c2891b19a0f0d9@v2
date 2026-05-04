---
name: Notion Tasks DB Reference
description: TRANS ALL DATABASE（タスクDB）の接続情報・プロパティ定義。notion-task-defineスキル使用時に参照する。
type: reference
originSessionId: cb907628-8b4d-4059-85f6-e1c50dee5e8c
---
## TRANS ALL DATABASE（Tasks）

- **Data Source ID**: `d911d2dd-0e82-4513-a5a8-2a8a8fc81d92`
- **DB URL**: `https://www.notion.so/41e6c1f00a8b405a95d7e94939fcccc9`
- **テンプレートページ**: `https://www.notion.so/4e6da1ee8abf43b3a6ca879be5a9ce3e`（ALL-Task-Light-FMT）
- **デフォルトAssignee**: Joh Hagane — `user://66abda93-3ad9-46bb-bfda-d827d9a44ab8`

## 主要プロパティ

| プロパティ | 型 | 選択肢 |
|-----------|-----|--------|
| 名称 | title | — |
| Note | text | — |
| Status | status | planned / In progress / Check / Pend / Done / Running / Fail |
| Routine | select | Yearly / Quarterly / Monthly / Weekly / Bi-weekly / Daily / Spot |
| タスク種別 | select | Task / MTG / GOAL / PKG / Issue / Idea / Inbox / Request / System / EN_PBI |
| date:次回着手:start | date | YYYY-MM-DD |
| date:Due:start | date | YYYY-MM-DD |
| Domain | relation | collection://5a071138-2d7a-4098-9463-1d50bfa93ab4 |
| Owner | person | — |
| Assignee | person | JSON配列 |

## ページテンプレート（本文が空の場合に挿入）

```markdown
## GOAL
- {達成基準を明確に書く}

## ToDo
- [ ] {ステップを具体的に書く}
- [ ] Owner Check
- [ ] Done

## Work Log

## 関連ドキュメント
- {関連URL・Slack投稿}
```
