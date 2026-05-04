---
name: manager
description: Weekly deadline monitoring, risk briefing, and operational status reporting
---

# Manager Skill — 期限管理・リスク報告・運用状態の監視

## 概要

Notion タスク DB から期限情報を自動取得し、**期限超過 / 期限間近のタスク** をトラッキング。
週次リスク状況を整理し、毎週月曜朝に Slack DM でブリーフィングを送信する。

Joh の「時間確保」「リスク管理」をサポートするオペレーション層エージェント。

---

## 実行パターン

### パターン A：定期実行（毎週月曜 09:15 JST）

```
STEP 1: Notion から Joh 担当タスクを読み込み
  - Assignee = "Joh Hagane"
  - Status ≠ "Done" かつ ≠ "Fail"
  - 全件取得

STEP 2: 期限分析
  【期限超過】期限が本日より前のタスク
  【期限間近】期限が今週中（本日～日曜）のタスク
  【来週以降】期限が翌週以降のタスク

STEP 3: リスク報告の準備
  - ~/agents/weekly/risks.md を Read
  - 5 つのリスク（R-1 ~ R-5）の現在ステータスを整理
  - 「トリガー条件」に該当するリスク（進行中、顕在化しかけ）を抽出

STEP 4: 週次運用ブリーフィングの生成
  - current_plan.md から「今週のマイルストーン」を抽出
  - risks.md から「懸案事項・ボトルネック」を抽出
  - 期限超過タスク + 期限間近タスク + リスク = 「今週確認事項」

STEP 5: Slack DM で通知
  形式: Manager Briefing
  内容: 期限超過 / 期限間近タスク + リスク status + 今週フォーカス

STEP 6: ローカルログ生成
  - ~/.claude/logs/manager-briefing/ に日付別に保存
  - 過去 4 週分を保持（ローテーション）
```

### パターン B：手動実行（「期限確認」「今週の状況」と言ったとき）

```
STEP 1-6: 上記と同じ処理
STEP 7: オンデマンド報告
  - Slack DM で即座に通知
  - または Chat で詳細レポート表示
```

---

## 実装詳細

### 入力：Notion タスク DB

| フィールド | 型 | 必須 | 用途 |
|-----------|-----|------|------|
| Assignee | select | ✅ | 「Joh Hagane」で フィルタ |
| Status | select | ✅ | "Done"/"Fail" を除外 |
| NextStart | date | ✅ | 「次回着手」の日付 |
| Deadline | date | ✅ | 期限日（期限分析） |
| Title | text | ✅ | タスク名表示 |
| Priority | select | ⚠️ | リスク評価に参照 |
| Description | rich_text | — | 詳細確認（必要な場合） |

### 期限分析ロジック

```python
today = datetime.now()

for task in notion_tasks:
    deadline = task.Deadline
    
    if deadline < today:
        category = "🔴 期限超過"
        days_overdue = (today - deadline).days
        
    elif deadline <= today + timedelta(days=7):
        category = "🟡 期限間近（今週）"
        days_until = (deadline - today).days
        
    else:
        category = "🟢 来週以降"
        days_until = (deadline - today).days
```

### リスク抽出ロジック

risks.md の 5 つのリスクについて：

```
R-1: DJ 営業利益改善
  現在地: 「シナリオ試算実行中（5/5 完了予定）」
  ブリーフィングに含める: Yes（試算完了待ち）
  
R-2: yappy Q3 投入
  現在地: 「進捗確認待ち（5/10 サントリー定例）」
  ブリーフィングに含める: Yes（来週の定例まで待機中）
  
R-3: AI 事業市場規模
  現在地: 「市場調査レポート収集中」
  ブリーフィングに含める: No（継続進行、アラート不要）
  
R-4: Joh の時間確保
  現在地: 「先週のストレスシグナル：低」
  ブリーフィングに含める: 「ストレスシグナル」として含める（監視継続）
  
R-5: エージェントシステム構築
  現在地: 「Phase A 進捗順調」
  ブリーフィングに含める: No（進捗順調、アラート不要）
```

### Slack DM フォーマット

```
【Manager Briefing】 2026-05-05 (Mon) 09:15

🔴 期限超過タスク（今すぐ確認）
  • [なし]

🟡 期限間近（今週中 ~ 日曜）
  • DJ M&A: 営業利益改善施策の詳細試算 【期限 5/5 18:00】
  • エージェント: current_plan.md 初版完成 【期限 5/5 22:00】

━━━━━━━━━━━━━━━━━━━━━━━━━

📊 リスク ステータス

R-1: DJ 営業利益改善
  ├─ status: 👉 シナリオ試算実行中
  └─ 確認: 5/5 夜に試算結果を確認し、5/7 review 会に備える

R-2: yappy Q3 投入タイムライン
  ├─ status: 👉 進捗確認待ち
  └─ 確認: 5/10 サントリー定例で状況確認

R-4: Joh の時間確保
  ├─ status: ✓ ストレスシグナル低い
  └─ 注視: 継続監視

━━━━━━━━━━━━━━━━━━━━━━━━━

📋 今週のフォーカス（current_plan から）

🔴 最優先
  ✓ 営業利益改善施策の詳細試算（5/5 18:00）
  ✓ 羽金さん・比企さんとの review 会（5/7 14:00）

🟡 次優先
  ✓ 会計基礎 Week 1（30% 達成目標）
  ✓ current_plan.md 初版完成（5/5 22:00）

━━━━━━━━━━━━━━━━━━━━━━━━━

💡 このブリーフィングについて

このメッセージは Manager スキルが自動生成しています。
質問・修正は Joh → AI に直接指示ください。

期限の追加 / 変更は Notion から実施。
リスク の追加 / 変更は ~/agents/weekly/risks.md から実施。
```

---

## リスク監視ルール

Manager が「アラート」するリスク条件：

| リスク | アラート条件 | 報告形式 |
|--------|-----------|---------|
| R-1: DJ 営業利益 | 試算完了待ち / 施策実行中 | 「確認: 5/5 試算結果」 |
| R-2: yappy Q3 | 定例待ち / 遅延兆候 | 「確認: 5/10 定例」 |
| R-3: AI 市場規模 | ステータス「調査中」なら非表示 | （継続進行） |
| R-4: 時間確保 | ストレスシグナル検出 | 「⚠️ ストレス兆候」 |
| R-5: エージェント構築 | Phase 完了時のみ | （進捗順調なら非表示） |

---

## Notion 連携の詳細

### MCP サーバー設定

Manager スキルは **Notion MCP** を使用：

```json
{
  "connector_uuid": "<notion-mcp-uuid>",
  "name": "notion-api",
  "url": "https://api.notion.com/v1"
}
```

### データベース URL（参照）

Joh のタスク DB は以下の参照メモリから取得：
```
~/.claude/projects/.../memory/reference_notion_tasks_db.md
```

このファイルに以下が記録されている：
- Database ID
- プロパティ定義（Assignee, Status, Deadline 等）

---

## 自動化スケジューリング

Remote Routine で以下を設定：

```
routine_name: "manager-weekly-briefing"
schedule: "0 9 * * 1"  # 毎週月曜 09:15 UTC（= 18:15 JST-1 時間）
           ※Asia/Tokyo は UTC+9 なので、9:00 UTC = 18:00 JST
           ※朝 09:15 JST = 00:15 UTC → cron は "15 0 * * 1" となる

input_prompt: |
  Manager スキルを実行。Notion から Joh 担当タスクを取得し、
  期限超過・期限間近・リスク状況をまとめて Slack DM で報告。
  
mcp_connections:
  - notion-api（Joh の Notion DB アクセス用）
```

---

## Phase B での統合

manager スキルが以下と連携：

| スキル / コンポーネント | 連携方法 |
|----------------------|---------|
| current_plan.md | Read して「今週のマイルストーン」を抽出 |
| risks.md | Read して 5 つのリスク status を監視 |
| Notion DB | Joh 担当タスクの期限・状態を取得 |
| Slack MCP | 毎週月曜朝に DM 送信 |
| joh_profile.md | ストレスシグナル検出時の対応判断 |

---

## 実装ガイド

### Step 1: Notion DB へのアクセス設定

```
reference_notion_tasks_db.md から以下を取得：
  - Database ID
  - Property names (Assignee, Status, Deadline)
```

### Step 2: Notion MCP 接続確認

```
Notion API をスキル内で呼び出し、以下を確認：
  - Joh Hagane のタスク取得可能か
  - Deadline フィールドが正しく読めるか
  - 日付フォーマットの変換が正確か
```

### Step 3: リスク抽出ロジックの実装

```
risks.md を Parse し、「アラート対象リスク」のみ抽出
  - Regular expression で「status:」行を検出
  - 「👉」（進行中）のリスクをハイライト
```

### Step 4: Slack 通知の形成と送信

```
テンプレートエンジン（または手動フォーマット）で通知メッセージを生成
Slack MCP で Joh に DM 送信
ログを ~/.claude/logs/manager-briefing/ に保存
```

### Step 5: テスト実行

```
手動で manager スキルを呼び出し（「期限確認」と言う）
Slack DM が受信できることを確認
リスク抽出が正確か確認
```

---

## トラブルシューティング

| 問題 | 原因 | 対応 |
|------|------|------|
| Notion DB が読めない | MCP 接続エラー / DB ID 誤り | reference_notion_tasks_db.md を確認 |
| 期限が正しく解析されない | 日付フォーマット齟齬 | Notion DB の Deadline フィールドの形式を確認 |
| Slack DM が送信されない | Slack MCP 未接続 / Joh の DM チャネル ID 不明 | Slack MCP 接続確認 |
| リスク抽出がスキップされる | risks.md のフォーマット変更 | ファイル内で「status:」「👉」の位置を確認 |

---

## 今後の拡張（Phase C 以降）

以下の機能は現在スコープ外（将来の追加候補）：

- ❌ タスク自動作成（Notion への新規タスク追加）
- ❌ 期限自動延長（ユーザー確認なしの自動リスケ）
- ❌ チーム向けレポート（Joh のみ、個人用）
- ✅（予定）期限超過時の自動エスカレーション（重要度 🔴 タスクなら即座に Slack）
- ✅（予定）複数事業の KPI 自動集計（Finance ペルソナ連携）

---

**実装予定**: 2026-05-05 ~ 2026-05-07
