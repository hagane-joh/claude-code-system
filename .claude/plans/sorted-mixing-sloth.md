# Phase D 実装計画 — マルチエージェント生産性システム最適化

## Context

Phase A〜C が完成済みで、5 つのコアスキル（advisor, analyzer, planner, manager, memory-save）と日次・週次自動実行が稼働中。Phase D では引き継ぎプロンプトに記載の未実装 3 項目を実装する：
1. enablement スキル（自動化監査・機会発見）
2. ペルソナ詳細化（Strategist / Finance の専用処理フロー）
3. KPI ダッシュボード（リアルタイム指標追跡ファイル）

---

## 実装ステップ

### Step 1: kpi_dashboard.md を新規作成
- **ファイル**: `~/agents/weekly/kpi_dashboard.md`
- **内容**: 信号機サマリー + 詳細テーブル + 手動更新ガイド
- **初期値**: `okr_snapshot.md` と `business_context.md` から転記
- **追跡指標**: DJ 月次営業利益、Joh 週次学習時間、DJ 買い手候補数、yappy 進捗率、AI 事業 KPI

### Step 2: enablement スキル新規作成
- **ファイル**: `~/.claude/skills/enablement/SKILL.md`（ディレクトリも新規作成）
- **機能**: pattern_observations.md から繰り返しタスクを検出 → automation_backlog.md を更新 → Slack DM で月次通知
- **実行パターン A**: 月次自動（毎月末日曜 21:00 Cron）
- **実行パターン B**: 手動（「自動化を見直したい」「enablement」発話時）

### Step 3: advisor/SKILL.md のペルソナ詳細化
- **ファイル**: `~/.claude/skills/advisor/SKILL.md`
- **変更箇所 1**: 163〜171行目（Strategist / Finance の1行説明）を詳細フローに置き換え
  - Strategist: 5 ステップのシナリオ分析フロー + 出力テンプレート + DJ M&A の具体例
  - Finance: 4 ステップの試算フロー + 出力テンプレート（確定値 vs 推定値の区別）+ DJ サンプル
- **変更箇所 2**: 他スキルとの連携テーブル（192〜197行目）に enablement 行を追加

---

## 変更対象ファイル

| ファイル | 変更種別 | 目的 |
|---------|---------|------|
| `~/agents/weekly/kpi_dashboard.md` | 新規作成 | KPI 一元管理・信号機ダッシュボード |
| `~/.claude/skills/enablement/SKILL.md` | 新規作成 | 自動化監査・機会発見スキル |
| `~/.claude/skills/advisor/SKILL.md` | 更新（163〜171行 + 連携テーブル） | Strategist / Finance ペルソナ強化 |

---

## Cron スケジュール（enablement）

enablement スキルは月次自動実行。週次（毎日曜 21:00）の Cron から起動し、スキル内部で「当月最終日曜か」を判定して実行/スキップする。設定は `/schedule` スキル経由で行う。

---

## 検証方法

1. **kpi_dashboard.md**: ファイルが `~/agents/weekly/` に存在し、信号機サマリーと詳細テーブルが正しく表示される
2. **enablement/SKILL.md**: `/enablement` コマンドで起動し、automation_backlog.md を参照できる
3. **advisor の Strategist モード**: `/advisor` 起動後「DJ 営業利益改善のシナリオを分析して」と入力し、5 ステップ + A/B/C テンプレートで応答されることを確認
4. **advisor の Finance モード**: 「広告費削減の試算をして」と入力し、確定値 vs 推定値の区別 + シナリオ試算表が出力されることを確認
