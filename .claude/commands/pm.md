---
description: Google SheetsのWBSを読んでプロジェクト進捗管理を行う。「進捗確認」「期限確認」「遅延」「今日のタスク」「ステータス集計」などPM関連の操作に使用。
---

Google Sheets WBSからプロジェクト状況を取得・分析します。

## 共通設定

```python
import sys, os
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks, days_until, parse_date
from datetime import date
sh = connect()
tasks = get_wbs_tasks(sh)
```

---

### 引数なし または「進捗」「status」
遅延中・期限間近・要確認タスクを表示:

```bash
python3 -c "
import sys, os
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks, days_until
from datetime import date

sh = connect()
tasks = get_wbs_tasks(sh)
today = date.today()

delayed   = [t for t in tasks if t['status'] == '遅延中']
due_soon  = [t for t in tasks if t['status'] not in ('完了','延期') and t['deadline'] and days_until(t['deadline']) is not None and 0 <= days_until(t['deadline']) <= 7]
check_now = [t for t in tasks if t['next_check'] and days_until(t['next_check']) == 0 and t['status'] not in ('完了','延期')]

print(f'=== 遅延中 ({len(delayed)}件) ===')
for t in delayed:
    person = f' [{t[\"person\"]}]' if t['person'] else ''
    print(f'  ❌ {t[\"task\"]}{person}  締切:{t[\"deadline\"]}')

print(f'\n=== 期限7日以内 ({len(due_soon)}件) ===')
for t in sorted(due_soon, key=lambda x: days_until(x['deadline']) or 99):
    d = days_until(t['deadline'])
    label = '今日' if d==0 else f'{d}日後'
    person = f' [{t[\"person\"]}]' if t['person'] else ''
    print(f'  ⚠️  {t[\"task\"]}{person}  {label}({t[\"deadline\"]})  [{t[\"status\"]}]')

print(f'\n=== 今日確認 ({len(check_now)}件) ===')
for t in check_now:
    person = f' [{t[\"person\"]}]' if t['person'] else ''
    print(f'  👀 {t[\"task\"]}{person}  [{t[\"status\"]}]')
"
```

---

### 「ステータス」「集計」「summary」
ステータス別タスク数を集計:

```bash
python3 -c "
import sys, os
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks

sh = connect()
tasks = get_wbs_tasks(sh)

from collections import Counter
cnt = Counter(t['status'] for t in tasks)
total = len(tasks)
print(f'WBS総タスク数: {total}件\n')
order = ['遅延中','確認待ち','進行中','継続中','着手前','延期','完了']
for s in order:
    if s in cnt:
        bar = '█' * min(cnt[s] // 5 + 1, 20)
        print(f'  {s:6} {cnt[s]:3}件  {bar}')
"
```

---

### 「担当者」「person」または担当者名を含む引数
担当者別タスク一覧:

```bash
python3 -c "
import sys, os, re
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks, days_until

sh = connect()
tasks = get_wbs_tasks(sh)
args = '$ARGUMENTS'

# 引数から担当者名を抽出（「担当者」「person」以外の部分）
name = re.sub(r'担当者|person', '', args).strip()

if name:
    targets = [t for t in tasks if name in t['person'] or name in t['owner']]
    print(f'{name} のタスク: {len(targets)}件\n')
else:
    # 担当者一覧を表示
    from collections import Counter
    persons = Counter()
    for t in tasks:
        if t['person'] and t['status'] not in ('完了','延期'):
            persons[t['person']] += 1
    print('担当者別アクティブタスク数:')
    for p, c in persons.most_common():
        print(f'  {p}: {c}件')
    sys.exit(0)

active = [t for t in targets if t['status'] not in ('完了','延期')]
done   = [t for t in targets if t['status'] == '完了']
print(f'アクティブ: {len(active)}件  完了: {len(done)}件\n')
for t in active:
    d = days_until(t['deadline']) if t['deadline'] else None
    deadline = f'  締切:{t[\"deadline\"]}({d}日後)' if d is not None else (f'  締切:{t[\"deadline\"]}' if t['deadline'] else '')
    print(f'  [{t[\"status\"]}] {t[\"task\"]}{deadline}')
"
```

---

### 「期限」「deadline」または「今週」「来週」
期限ベースのタスク一覧:

```bash
python3 -c "
import sys, os
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks, days_until
from datetime import date

sh = connect()
tasks = get_wbs_tasks(sh)
args = '$ARGUMENTS'

# 範囲設定
if '今週' in args:
    max_days = 7
elif '来週' in args:
    max_days = 14
else:
    max_days = 30

with_deadline = [
    t for t in tasks
    if t['deadline']
    and t['status'] not in ('完了','延期')
    and days_until(t['deadline']) is not None
    and days_until(t['deadline']) <= max_days
]
with_deadline.sort(key=lambda x: days_until(x['deadline']) or 999)

print(f'期限{max_days}日以内のタスク: {len(with_deadline)}件\n')
for t in with_deadline:
    d = days_until(t['deadline'])
    if d < 0:   icon = '🔴 期限切れ'
    elif d == 0: icon = '🔴 今日'
    elif d <= 3: icon = f'🟡 {d}日後'
    else:        icon = f'🟢 {d}日後'
    person = f'  [{t[\"person\"]}]' if t['person'] else ''
    print(f'  {icon} ({t[\"deadline\"]}) [{t[\"status\"]}] {t[\"task\"]}{person}')
"
```

---

### 「タスク詳細」「要件定義」「breakdown」+ タスク名
タスクを検索して詳細を表示し、要件定義・サブタスクをサポート:

```bash
python3 -c "
import sys, os, re
sys.path.insert(0, os.path.expanduser('~/scripts'))
from pm_sheets import connect, get_wbs_tasks

sh = connect()
tasks = get_wbs_tasks(sh)
args = '$ARGUMENTS'
keyword = re.sub(r'タスク詳細|要件定義|breakdown', '', args).strip()

if not keyword:
    print('タスク名を指定してください: /pm タスク詳細 <タスク名>')
    sys.exit(0)

matches = [t for t in tasks if keyword in t['task']]
if not matches:
    print(f'\"{keyword}\" に一致するタスクが見つかりません')
    sys.exit(0)

for t in matches:
    print(f'タスク名: {t[\"task\"]}')
    print(f'ステータス: {t[\"status\"]}')
    print(f'締切: {t[\"deadline\"] or \"未設定\"}')
    print(f'次回確認: {t[\"next_check\"] or \"未設定\"}')
    print(f'責任者: {t[\"owner\"] or \"未設定\"}')
    print(f'担当者: {t[\"person\"] or \"未設定\"}')
    print(f'メモ: {t[\"note\"] or \"なし\"}')
    print(f'シート行: {t[\"row\"]}')
    print()
"
```

このコマンドの後、Claudeは以下を行う:
- タスクの内容・目的を確認
- 要件・完了条件・サブタスクを整理
- ユーザーと対話しながら詳細化する

---

### 「スラック」「slack」「送信」
現在の進捗サマリーをSlackに送信:

```bash
python3 ~/scripts/pm_report.py
```

---

## 実行手順

1. `$ARGUMENTS` に合ったコマンドを実行
2. 結果を日本語で整形して表示
3. 「タスク詳細/要件定義」モードでは対話的にサポートを続ける
4. ステータス変更・メモ更新が必要な場合は行番号を使って提案する
