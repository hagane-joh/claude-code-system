---
name: notion-task-define
description: >
  Notionのタスクに要件定義・プロパティを設定するスキル。既存タスクの検索・更新と新規タスク作成の両方に対応する。
  ユーザーが「タスクの要件を定義したい」「タスクを作成したい」「Notionタスクに書き込みたい」「タスクの○○を設定したい」「タスク管理」などを言及した場合、または特定のタスク名を挙げながら進捗・期限・担当などについて話したときに必ず使用する。
  自然言語でタスクを特定し、推測できるプロパティを先に提案したうえで最小限のヒアリングを行い、プロパティ更新とページ内容の構造化書き込みを実施する。
---

## 概要

Notionの TRANS ALL DATABASE（Tasks DB）に対して以下を行う：

1. **タスク特定** — 自然言語で検索、または新規作成かを確認
2. **自動推測** — 既存の内容・文脈からプロパティを先読みして提案
3. **最小ヒアリング** — 不明な項目だけ質問
4. **書き込み** — プロパティ更新＋ページ本文が空ならテンプレートを挿入

---

## データベース情報

- **Data Source ID**: `d911d2dd-0e82-4513-a5a8-2a8a8fc81d92`
- **DB URL**: `https://www.notion.so/41e6c1f00a8b405a95d7e94939fcccc9`
- **デフォルトAssignee**: Joh Hagane（`user://66abda93-3ad9-46bb-bfda-d827d9a44ab8`）

---

## プロパティ一覧と設定ルール

| プロパティ名 | 型 | 選択肢・形式 | 判断ルール |
|-------------|-----|-------------|-----------|
| `名称` | text (title) | 自由記述 | 必須 |
| `Note` | text | 自由記述 | タスクの目的・概要を1〜3文でまとめる |
| `Status` | status | `planned` / `In progress` / `Check` / `Pend` / `Done` / `Running` / `Fail` | 作業着手済みなら `In progress`、未着手なら `planned` |
| `Routine` | select | `Yearly` / `Quarterly` / `Monthly` / `Weekly` / `Bi-weekly` / `Daily` / `Spot` | 繰り返しでなければ `Spot` |
| `タスク種別` | select | `Task` / `MTG` / `GOAL` / `PKG` / `Issue` / `Idea` / `Inbox` / `Request` / `System` / `EN_PBI` | 通常は `Task`、複数サブタスクを束ねる場合は `PKG` |
| `date:次回着手:start` | date | `YYYY-MM-DD` | 明示がなければ「今日」を提案 |
| `date:Due:start` | date | `YYYY-MM-DD` | 期限を必ず確認 |
| `Domain` | relation | ドメイン名で検索してURLを設定 | プロジェクト紐付けが必要なら設定 |
| `Owner` | person | ユーザーID | 完了承認が必要な場合のみ設定 |
| `Assignee` | person | ユーザーID（JSON配列） | 基本はデフォルトAssignee（自分） |

---

## ステップ 1：タスク特定

### 既存タスクの場合
`notion-search` でキーワード検索し、候補を提示してユーザーに選ばせる。複数ヒットした場合はタイトル一覧を表示して確認を取る。

```
notion-search: query = ユーザーの発言から抽出したキーワード, query_type = "internal"
```

特定できたら `notion-fetch` でページ全体（プロパティ＋本文）を取得する。

### 新規タスクの場合
タスク名だけ先に確認し、あとのプロパティはヒアリングで埋める。

---

## ステップ 2：自動推測とヒアリング

取得した情報（ページ本文・プロパティ・ユーザーの発言）から以下を推測し、**確認テーブル**として提示する：

```
**確認済み・提案する項目**

| プロパティ | 値 | 根拠 |
|-----------|-----|------|
| Status    | In progress | WBSにIn progressの行あり |
| Routine   | Spot        | 移行作業のため単発と判断 |
| 次回着手   | 2026-04-19  | 既設定値 |
...

**確認させてください**
Q1. タスク種別：Task / PKG / MTG / ... どれですか？
Q2. Due（完了期限）：いつですか？
Q3. Domainへの紐付けは必要ですか？
Q4. Owner（承認者）は必要ですか？
```

推測できるものはまとめて提示し、不明な項目のみ質問する。質問はまとめて一度に出す（往復を最小化する）。

---

## ステップ 3：書き込み

### プロパティ更新（既存タスク）

```
notion-update-page:
  page_id: <タスクのID>
  command: update_properties
  properties:
    Status: "In progress"
    Routine: "Spot"
    タスク種別: "Task"
    Note: "..."
    date:次回着手:start: "2026-04-19"
    date:次回着手:is_datetime: 0
    date:Due:start: "2026-04-26"
    date:Due:is_datetime: 0
    Assignee: '["user://66abda93-3ad9-46bb-bfda-d827d9a44ab8"]'
```

Domainがある場合は先に `notion-search` でドメインページを検索し、URLを取得してからrelationに設定する。

### コンテンツ書き込み（本文が空の場合のみ）

ページ本文が空、または `<empty-block/>` のみの場合、以下のテンプレートを書き込む：

```markdown
## GOAL
- {達成基準を明確に書く}

## ToDo
- [ ] {達成基準へと到達するためのステップを、なるべく具体的に書く}
- [ ] Owner Check
- [ ] Done

## Work Log

## 関連ドキュメント
- {タスクに関連のあるページURL や Slack 投稿があれば貼る}
```

ヒアリングで得た情報があれば `{...}` 部分を実際の内容に置き換えて書き込む。

既にページ本文に内容がある場合は上書きしない。

### 新規タスク作成

```
notion-create-pages:
  parent:
    type: data_source_id
    data_source_id: d911d2dd-0e82-4513-a5a8-2a8a8fc81d92
  pages:
    - properties:
        名称: "タスク名"
        Note: "..."
        Status: "planned"
        Routine: "Spot"
        タスク種別: "Task"
        date:次回着手:start: "YYYY-MM-DD"
        date:次回着手:is_datetime: 0
        date:Due:start: "YYYY-MM-DD"
        date:Due:is_datetime: 0
        Assignee: '["user://66abda93-3ad9-46bb-bfda-d827d9a44ab8"]'
      content: |
        ## GOAL
        - {達成基準}

        ## ToDo
        - [ ] {ステップ}
        - [ ] Owner Check
        - [ ] Done

        ## Work Log

        ## 関連ドキュメント
        - {関連URL}
```

---

## ステップ 4：書き込み内容の確認

書き込み後に必ず `notion-fetch` でページを再取得し、プロパティと本文が意図通りに書き込まれているかを確認する。

確認ポイント：
- 設定したプロパティが全件反映されているか
- ページ本文のGOAL・ToDoがタスク内容に合った文言になっているか
- `{...}` のようなプレースホルダーが残っていないか

問題があれば `notion-update-page` で修正する。

---

## 完了後の報告

更新・作成後は以下の形式で結果を報告する：

```
✅ 「タスク名」を作成／更新しました
🔗 https://www.notion.so/...

| プロパティ | 設定値 |
|-----------|--------|
| Status    | planned |
| Due       | 2026-04-26 |
...

**ページ本文（確認済み）**
## GOAL
- ...
## ToDo
- [ ] ...
```
