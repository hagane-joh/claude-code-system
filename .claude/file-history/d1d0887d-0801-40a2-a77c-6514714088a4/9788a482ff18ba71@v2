# 生産性向上エージェントシステム — 実装計画

## Context

Joh Hagane の全ワークを Claude Code ベースに統合し、10 の役割を持つエージェントが協調して動く個人生産性システムを構築する。既存の life-log パイプライン（朝晩日報 + Slack 収集）の上に、自分理解の蓄積と事業計画の週次更新サイクルを追加する。

---

## アーキテクチャ方針

### エージェント階層

```
USER
  ↓
[アドバイザー] ← すべての入口。コンテキスト読み込み後にルーティング
  ├── [マネージャー]   — 期限・リスク管理（日次 cron）
  ├── [アナライザー]   — 市場リサーチ・ファクト収集
  ├── [ストラテジスト] — アドバイザー内のペルソナモード
  ├── [ファイナンス]   — アドバイザー内のペルソナモード
  ├── [プランナー]     — 戦略 → Notion タスク化
  ├── [PM]             — アドバイザー内のペルソナモード（既存 pm コマンドを拡張）
  ├── [ジュニア]       — その場のセッションで対応（専用スキル不要）
  ├── [メンター]       — アドバイザー内のペルソナモード
  └── [イネイブルメント] — 自動化監査（月次）
```

- 専用スキル (SKILL.md): advisor, manager, analyzer, planner, enablement の **5 つ**
- ペルソナモード: ストラテジスト、ファイナンス、PM、メンター、ジュニア は advisor 内で切り替え
- MCP サーバー数: Slack + Notion + WebSearch + Google Calendar = 最大 4 つ（推奨 5–8 以内）

---

## ファイル構造

```
~/agents/
├── context/
│   ├── joh_profile.md         ← Joh の自己理解（価値観・仕事の癖・ストレスサイン）
│   ├── business_context.md    ← trns.ltd の事業文脈・主要ステークホルダー
│   ├── frameworks.md          ← システム原型・山口周平・仕事の型（非処方的参照）
│   └── stress_signals.md      ← ストレス下のサインと対応方針
├── weekly/
│   ├── current_plan.md        ← 今週の戦略フォーカス（組織/個人×機会/戦略/構築/推進）
│   ├── okr_snapshot.md        ← KPI 最新値
│   └── risks.md               ← 進行中リスク一覧
└── logs/
    ├── pattern_observations.md ← 日次ログから自動抽出したパターン観察
    ├── decision_log.md         ← 重要決定の記録（継続性のため）
    └── automation_backlog.md   ← イネイブルメントが発見した自動化候補

~/.claude/skills/
├── [既存スキルは変更なし]
├── advisor/SKILL.md            ← オーケストレーター（最優先で実装）
├── manager/SKILL.md            ← 期限・リスク管理
├── analyzer/SKILL.md           ← リサーチ・ファクト収集
├── planner/SKILL.md            ← 戦略 → タスク化（notion-task-define を拡張）
└── enablement/SKILL.md         ← 自動化監査
```

---

## 実装フェーズ

### Phase A — 基盤構築（最優先）

1. `~/agents/` ディレクトリ構造を作成
2. `joh_profile.md` を Joh と協働で作成（価値観・コミュニケーション傾向・ストレスサイン）
3. `business_context.md` を作成（trns.ltd の現状・DJ M&A 案件含む）
4. `frameworks.md` を作成（非処方的フレームワーク参照リスト）
5. `current_plan.md` 初版を作成（テンプレート兼今週の計画）
6. `advisor/SKILL.md` を作成（コンテキスト読み込み → ルーティング）

**完了条件:** 「相談したい」と言えばアドバイザーが Joh のプロフィールを読んだ上で応答する

### Phase B — 日常運用の自動化

1. `manager/SKILL.md` を作成（Notion タスク期限チェック + 週次リスクブリーフィング）
2. `daily-evening/SKILL.md` に Step 追加: `pattern_observations.md` へのパターン書き込み
3. Remote Routine で週次事業計画更新サイクル（日曜 22:00 JST）を設定

**完了条件:** 毎日のライフログが agent memory に自動反映される。月曜にリスクブリーフィングが届く

### Phase C — 戦略・分析レイヤー

1. `analyzer/SKILL.md` を作成（WebSearch + Facts/Interpretations/Unknowns 形式）
2. `planner/SKILL.md` を作成（仕事の型マトリクスでタスク分類 → Notion 作成）
3. アドバイザーにストラテジスト・ファイナンス・メンターのペルソナモードを追加
4. `stress_signals.md` を Phase A–B のパターンから作成

**完了条件:** 「この市場を調べて」→「戦略的含意は?」→「Notion にタスク作成」が 1 つの会話で完結する

### Phase D — 自動化・最適化（継続）

1. `enablement/SKILL.md` を作成（recurring タスクの自動化監査）
2. `automation_backlog.md` の初版を手動で作成（Joh の繰り返しタスクを棚卸し）
3. `joh_profile.md` の月次レビューサイクルを設定

---

## 週次事業計画サイクル（日曜 22:00 JST）

```
STEP 1: 先週のデータ読み込み（life-log + Notion タスク完了状況）
STEP 2: ストラテジストペルソナ → current_plan.md 草案生成
STEP 3: マネージャーペルソナ → 翌 2 週間の期限確認 → risks.md 更新
STEP 4: ファイナンスペルソナ → okr_snapshot.md 更新（データがあれば）
STEP 5: Slack DM で Joh に通知（焦点・要確認事項・ファイルへのパス）
```

---

## 重要な設計決定

| 決定 | 選択 | 理由 |
|------|------|------|
| エージェント数 | 5 スキル + 5 ペルソナモード | 10 独立スキルは MCP 複雑度が上がり非効率 |
| メモリ場所 | ファイルベース `~/agents/` | Notion より高速・MCP 不要・常時参照可能 |
| 週次計画形式 | 単一 Markdown ファイル | 仕事の型マトリクス準拠、90 秒で読める |
| joh_profile.md の作成方法 | Joh と協働で記述 | 自動生成では価値観レベルの理解が得られない |
| 既存スキルの扱い | 変更なし・追加のみ | life-log が壊れてもエージェント層が独立して機能する |

---

## 変更対象ファイル

### 新規作成
- `~/agents/context/joh_profile.md`
- `~/agents/context/business_context.md`
- `~/agents/context/frameworks.md`
- `~/agents/context/stress_signals.md`
- `~/agents/weekly/current_plan.md`
- `~/agents/weekly/okr_snapshot.md`
- `~/agents/weekly/risks.md`
- `~/agents/logs/pattern_observations.md`
- `~/agents/logs/decision_log.md`
- `~/.claude/skills/advisor/SKILL.md`
- `~/.claude/skills/manager/SKILL.md`
- `~/.claude/skills/analyzer/SKILL.md`
- `~/.claude/skills/planner/SKILL.md`
- `~/.claude/skills/enablement/SKILL.md`

### 既存ファイル修正
- `~/.claude/skills/daily-evening/SKILL.md` — Step 10 追加: pattern_observations.md への書き込み

### Remote Routines（新規）
- 週次事業計画更新（日曜 22:00 JST）
- 月曜朝リスクブリーフィング（09:15 JST、月曜のみ）

---

## 検証方法

1. **Phase A 完了確認**: 「ちょっと相談したい」とタイプ → advisor が joh_profile.md を参照して返答
2. **Phase B 完了確認**: 月曜朝に Slack DM でリスクブリーフィングが届く
3. **Phase C 完了確認**: 「競合を調べて → 戦略を考えて → タスク化して」が一連で完結する
4. **週次サイクル確認**: 月曜に current_plan.md が更新されており、内容が先週のログに基づいている
