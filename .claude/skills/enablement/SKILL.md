---
name: enablement
description: 自動化監査・機会発見スキル。「自動化を見直したい」「enablement」「automation backlog」「自動化機会」などで起動。月次 Cron からも自動起動される。現在の自動化状況を評価し、次の自動化機会を発見・提案して automation_backlog.md を更新する。
---

# Enablement Skill — 自動化監査・機会発見

## 概要

Joh の繰り返しタスク・定型業務を棚卸しし、自動化できる機会を発見・優先順位付けして automation_backlog.md を最新化する。月次自動実行と手動実行の 2 パターンに対応する。

---

## 実行パターン

### パターン A：月次自動実行（毎月最終日曜 21:00）

```
STEP 1: 現状スナップショット取得
  Read: ~/agents/logs/automation_backlog.md
  Read: ~/agents/logs/pattern_observations.md（直近 4 週間分）
  Read: ~/agents/context/joh_profile.md（繰り返しタスク・弱みの確認）

STEP 2: 実施状況の分類
  自動化リストを以下に再分類：
  ✅ 実装済み・稼働中（効果あり）
  ✅ 実装済み・未使用 or 低頻度（見直し候補）
  🔄 実装中（進捗確認）
  📋 候補・未着手（優先順位付け）
  🔵 廃止候補（価値が低いと判断）

STEP 3: 新規機会の発見
  pattern_observations.md の直近 4 週間から以下を検出：
  (a) 繰り返し登場する「手動タスク」の記述
  (b) 「いつも〇〇が手間」「〇〇を毎回やっている」などの表現
  (c) 学習進捗・KPI 追跡で未計測のまま放置されているメトリクス
  (d) ストレスシグナルと相関する反復業務

STEP 4: 優先度マトリクス評価
  新規候補を「価値 × 実装難度」で評価：
  
  価値の判定基準：
  - 高: 月 2 時間以上の短縮 or Joh の弱み（オペレーション管理）に直結
  - 中: 月 1-2 時間の短縮 or 精度向上
  - 低: 月 1 時間未満、または Joh があまり使わない業務
  
  実装難度の判定基準：
  - 低: 既存 MCP（Slack/Notion/Calendar）の組み合わせのみ
  - 中: 新規 MCP 1 個追加 or 既存スキルの拡張
  - 高: 新規 MCP 複数 or 外部 API 連携 or 複雑なデータ変換

STEP 5: automation_backlog.md の更新
  以下を実行：
  (a) ✅ 実装済み欄の「効果」を最新値に更新（パターン観察から算出）
  (b) 🔄 実装中欄のステータスを更新
  (c) 新規候補を適切なセルに追加（優先度順）
  (d) 廃止候補を [G] 低価値欄へ移動
  (e) 最終更新日を今日の日付に更新

STEP 6: Slack DM で月次サマリー通知
  月次自動化監査レポートを Joh の Slack DM に送信

STEP 7: ローカルログ保存
  ~/.claude/logs/enablement/ に YYYY-MM-DD.md として保存
```

### パターン B：手動実行（「自動化を見直したい」「enablement」と言ったとき）

```
STEP 1-5: 上記と同じ処理
STEP 6: Chat に詳細レポートを表示（Slack DM は任意）
STEP 7: 「backlog に追加しますか」と確認してから更新
```

---

## 実施状況の分類ルール

### ✅ 実装済み・稼働中の判定

pattern_observations.md から以下を確認：
- 当該スキル名が直近 4 週間の記録に「使用した」として登場している
- ストレスシグナルが「当該タスクに起因」として登場していない

### 🔄 実装中の判定

- automation_backlog.md の「実装中」欄に記載あり
- かつ pattern_observations.md にその完了の記録がない

### 新規機会の検出パターン

| 検出シグナル | 分類先 | 例 |
|------------|------|-----|
| 「毎週〇〇している」の記述 | 高価値・難度に応じて A/B/E | 「毎週 KPI を手で転記」→ [B] |
| ストレスシグナルと相関 | 高価値として評価 | 「期限管理ストレス」→ manager 活用度確認 |
| 学習進捗が未計測 | 中価値・低難度 | Google Calendar 学習時間集計 |
| 繰り返し判断の型化 | Enablement 候補 | 「判断プロセス」の advisor 誘導自動化 |

---

## Slack DM フォーマット（月次）

```
【Enablement 月次自動化監査】YYYY-MM-DD

━━━━━━━━━━━━━━━━━━━━━━━
📊 現在の自動化状況

✅ 稼働中（X 個）
  • daily-morning / daily-evening — 毎日の 45 分短縮
  • notion-daily-triage — 毎朝 15 分短縮
  • life-log-remind (Cron) — リマインド自動化
  （...）

🔄 実装中（X 個）
  • B1: 週次事業計画の自動更新（進捗: ___%）
  • B2: 月次リスク報告 Manager（進捗: ___%）

📋 新規候補（発見: X 個）
  • [発見した新規機会のリスト]

━━━━━━━━━━━━━━━━━━━━━━━
🎯 優先度マトリクス（新規候補）

                低難度      中難度      高難度
高価値    [NEW]       [NEW]
中価値    [NEW]
低価値    （なし）

━━━━━━━━━━━━━━━━━━━━━━━
💡 今月の推奨アクション

1. [最優先候補 1 件] — 理由: 〇〇
2. [次点候補 1 件] — 理由: 〇〇

判断は Joh に委ねます。
automation_backlog.md を更新しました。

→ 詳細: ~/agents/logs/automation_backlog.md
```

---

## 他スキルとの連携

| スキル | 連携方法 |
|--------|---------|
| daily-evening | pattern_observations.md 経由で繰り返しタスクを検出 |
| manager | 未使用スキルを「自動化機会」として指摘 |
| memory-save | 新しい自動化パターンを preferences.md に記録（オプション） |
| planner | 新規自動化候補を「enablement スキル作成タスク」として Notion 化（オプション） |

---

## 自動化スケジューリング

Remote Routine で以下を設定：

```
routine_name: "enablement-monthly-audit"
schedule: "0 21 * * 0"  # 毎週日曜 21:00（月次は enablement 自身が「月末かどうか」を判定）

判定ロジック：
  - 実行日が当月の最終日曜（日付が 25 日以降 かつ 曜日が日曜）であれば月次監査を実行
  - それ以外は何もしない（静かに終了）

input_prompt: |
  enablement スキルを実行。
  今月が月末最終日曜の場合、自動化監査を実施して Slack DM で報告。
  それ以外は何もしないで終了。

mcp_connections:
  - slack（DM 送信用）
```

---

## 実装ガイド

### Step 1: automation_backlog.md の読み込みと現状把握
pattern_observations.md から直近 4 週分（YYYY 年 MM 月の全 YYYY-MM-DD 見出し）を取得し、スキル名・タスク名の出現頻度を集計する。

### Step 2: 新規機会の検出
「繰り返し」「毎〇〇」「また〇〇」などの表現を自然言語で検出し、未自動化タスクとして候補化する。

### Step 3: backlog 更新
実施状況の再分類 + 新規候補の追加を automation_backlog.md に書き込む。最終更新日を必ず更新する。

---

## エラーハンドリング

| 状況 | 対応 |
|------|------|
| pattern_observations.md の該当月データが少ない | 「データ不足のため機会検出精度が低い」と明記して実行 |
| 新規候補が見つからない | 「今月は新規自動化機会なし」を Slack で報告して正常終了 |
| automation_backlog.md の書き込みエラー | ファイルを確認し、手動で更新するよう Slack に指示 |
