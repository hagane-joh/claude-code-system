---
description: KLMSの履修情報・課題・お知らせを取得して管理する。「課題一覧」「締切確認」「講義一覧」「提出状況」「小テスト」「ディスカッション」「メッセージ」「カレンダー」「ルーブリック」「ページ」などKLMS関連の操作を求められたときに使用。
---

KLMS (Keio Canvas LMS) の情報を取得して表示します。

## 認証情報の取得

```bash
TOKEN=$(head -1 ~/.env)
```

ベースURL: `https://lms.keio.jp/api/v1`
認証ヘッダー: `Authorization: Bearer $TOKEN`

## 操作モード

`$ARGUMENTS` の内容によって以下を実行:

---

### 引数なし または「課題」「assignments」
未完了アイテムを提出状態付きで表示（未提出／提出済採点待ち／採点済を区別）:

```bash
TOKEN=$(head -1 ~/.env)

COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/planner/items?per_page=50" \
  | python3 -c "
import json, sys, os, urllib.request, re
from datetime import datetime, timezone

data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー:', data); sys.exit(1)

token = open(os.path.expanduser('~/.env')).readline().strip()
courses_raw = '''$COURSES'''
try:
    courses = json.loads(courses_raw)
    course_map = {str(c['id']): c['name'] for c in courses if isinstance(courses, list)}
except:
    course_map = {}

def api(url):
    try:
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read())
    except: return None

def short_name(full):
    m = re.search(r'[\u3000](.+)$', full)
    return m.group(1) if m else full

now = datetime.now(timezone.utc)
type_labels = {'assignment': '課題', 'quiz': '小テスト', 'discussion_topic': 'ディスカッション', 'announcement': 'お知らせ'}

items = []
for item in data:
    pt = item.get('plannable_type', '')
    p = item.get('plannable', {})
    due = p.get('due_at', '')
    title = p.get('title', p.get('name', '(タイトル不明)'))
    course_id = str(item.get('course_id', ''))
    override = item.get('planner_override') or {}
    if override.get('marked_complete', False):
        continue

    # 提出状態を取得（assignmentのみ）
    sub_state = None
    score = None
    if pt == 'assignment':
        assignment_id = p.get('id')
        if assignment_id and course_id:
            sub = api(f'https://lms.keio.jp/api/v1/courses/{course_id}/assignments/{assignment_id}?include[]=submission')
            if sub:
                s = sub.get('submission') or {}
                sub_state = s.get('workflow_state')
                score = s.get('score')

    items.append({
        'type': pt, 'title': title, 'due': due,
        'course_id': course_id, 'sub_state': sub_state, 'score': score,
        'course_name': short_name(course_map.get(course_id, ''))
    })

items.sort(key=lambda x: x.get('due') or 'z')

if not items:
    print('未完了の課題・予定はありません')
    sys.exit(0)

# 状態別に分類して表示
unsubmitted = [x for x in items if x['sub_state'] in (None, 'unsubmitted') or x['type'] != 'assignment']
pending     = [x for x in items if x['sub_state'] == 'submitted']
graded      = [x for x in items if x['sub_state'] == 'graded']

def due_label(due_str):
    if not due_str: return '締切なし'
    try:
        dt = datetime.fromisoformat(due_str.replace('Z', '+00:00'))
        diff = (dt - now).days
        if diff < 0: return f'期限切れ ({abs(diff)}日前)'
        if diff == 0: return f'今日締切 ({dt.astimezone().strftime(\"%H:%M\")})'
        return f'{diff}日後 ({dt.strftime(\"%m/%d %H:%M\")})'
    except: return due_str

print(f'=== 未提出 ({len(unsubmitted)}件) ===')
for i, x in enumerate(unsubmitted, 1):
    label = type_labels.get(x['type'], x['type'])
    print(f'{i}. ❌ [{label}] {x[\"title\"]}')
    print(f'   締切: {due_label(x[\"due\"])}  {x[\"course_name\"]}')
    print()

if pending:
    print(f'=== 提出済・採点待ち ({len(pending)}件) ===')
    for i, x in enumerate(pending, 1):
        print(f'{i}. 📤 {x[\"title\"]}')
        print(f'   締切: {due_label(x[\"due\"])}  {x[\"course_name\"]}')
        print()

if graded:
    print(f'=== 採点済 ({len(graded)}件) ===')
    for i, x in enumerate(graded, 1):
        score_label = f'  スコア: {x[\"score\"]}点' if x['score'] is not None else ''
        print(f'{i}. ✅ {x[\"title\"]}{score_label}  {x[\"course_name\"]}')
    print()
"
```

---

### 「提出状況」「submissions」「未提出」
全課題の提出状況（未提出/提出済/採点済）を表示:

```bash
TOKEN=$(head -1 ~/.env)

# コース一覧取得
COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

echo "$COURSES" | python3 -c "
import json, sys, subprocess, os
from datetime import datetime, timezone

courses = json.load(sys.stdin)
if isinstance(courses, dict): print('エラー:', courses); sys.exit(1)

token = open(os.path.expanduser('~/.env')).readline().strip()
now = datetime.now(timezone.utc)

all_items = []
for course in courses:
    cid = course['id']
    cname_full = course['name']
    # 科目名だけ抽出（全角スペース以降）
    import re
    m = re.search(r'[\u3000](.+)$', cname_full)
    cname = m.group(1) if m else cname_full

    import urllib.request
    try:
        url = f'https://lms.keio.jp/api/v1/courses/{cid}/assignments?include[]=submission&per_page=100'
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=15) as r:
            assignments = json.loads(r.read())
    except: continue

    if not isinstance(assignments, list): continue
    for a in assignments:
        sub = a.get('submission') or {}
        state = sub.get('workflow_state', 'unsubmitted')
        due = a.get('due_at', '')
        score = sub.get('score')
        pts = a.get('points_possible')

        if state == 'graded':
            status = f'採点済 {score}/{pts}点' if score is not None else '採点済'
            icon = '✅'
        elif state == 'submitted':
            status = '提出済'
            icon = '📤'
        else:
            icon = '❌'
            if due:
                try:
                    dt = datetime.fromisoformat(due.replace('Z','+00:00'))
                    diff = (dt - now).days
                    status = f'未提出 (期限切れ {abs(diff)}日前)' if diff < 0 else f'未提出 ({diff}日後)'
                except: status = '未提出'
            else: status = '未提出(締切なし)'

        all_items.append({'course': cname, 'title': a['name'], 'status': status, 'icon': icon, 'due': due, 'state': state})

all_items.sort(key=lambda x: (0 if x['state']=='unsubmitted' else 1, x['due'] or 'z'))

print(f'課題提出状況: {len(all_items)}件\n')
current_course = ''
for item in all_items:
    if item['course'] != current_course:
        print(f'■ {item[\"course\"]}')
        current_course = item['course']
    print(f'  {item[\"icon\"]} {item[\"title\"]}')
    print(f'     {item[\"status\"]}')
"
```

---

### 「小テスト」「quiz」「quizzes」
全講義の小テスト一覧と提出状況を表示:

```bash
TOKEN=$(head -1 ~/.env)
COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

echo "$COURSES" | python3 -c "
import json, sys, os, re, urllib.request
from datetime import datetime, timezone

courses = json.load(sys.stdin)
if isinstance(courses, dict): print('エラー:', courses); sys.exit(1)
token = open(os.path.expanduser('~/.env')).readline().strip()
now = datetime.now(timezone.utc)

def api(url):
    try:
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())
    except: return None

found = 0
for course in courses:
    cid = course['id']
    m = re.search(r'[\u3000](.+)$', course['name'])
    cname = m.group(1) if m else course['name']

    quizzes = api(f'https://lms.keio.jp/api/v1/courses/{cid}/quizzes?per_page=100')
    if not quizzes or isinstance(quizzes, dict): continue
    if not quizzes: continue

    print(f'■ {cname}')
    found += 1
    for q in quizzes:
        qid = q['id']
        due = q.get('due_at', '')
        pts = q.get('points_possible', '')
        allowed = q.get('allowed_attempts', -1)
        attempts_label = '無制限' if allowed == -1 else f'{allowed}回'

        # 提出状況
        subs = api(f'https://lms.keio.jp/api/v1/courses/{cid}/quizzes/{qid}/submissions?per_page=10')
        sub_list = subs.get('quiz_submissions', []) if isinstance(subs, dict) else []
        if sub_list:
            latest = sub_list[-1]
            attempts_done = latest.get('attempt', 0)
            score = latest.get('score')
            kept = latest.get('kept_score')
            wf = latest.get('workflow_state', '')
            if wf == 'complete':
                sub_label = f'提出済({attempts_done}回目) スコア:{kept if kept is not None else score}'
                icon = '✅'
            else:
                sub_label = f'進行中({attempts_done}回目)'
                icon = '⏳'
        else:
            icon = '❌'
            sub_label = '未提出'

        if due:
            try:
                dt = datetime.fromisoformat(due.replace('Z','+00:00'))
                diff = (dt - now).days
                due_label = f'期限切れ({abs(diff)}日前)' if diff < 0 else f'{diff}日後 ({dt.strftime(\"%m/%d %H:%M\")})'
            except: due_label = due
        else: due_label = '締切なし'

        print(f'  {icon} {q[\"title\"]}')
        print(f'     締切:{due_label}  {pts}点  制限:{attempts_label}回  {sub_label}')
    print()

if found == 0: print('小テストはありません')
"
```

---

### 「ディスカッション」「discussions」
各講義のディスカッション課題を表示:

```bash
TOKEN=$(head -1 ~/.env)
COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

echo "$COURSES" | python3 -c "
import json, sys, os, re, urllib.request
from datetime import datetime, timezone

courses = json.load(sys.stdin)
if isinstance(courses, dict): print('エラー'); sys.exit(1)
token = open(os.path.expanduser('~/.env')).readline().strip()
now = datetime.now(timezone.utc)

def api(url):
    try:
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())
    except: return None

for course in courses:
    cid = course['id']
    m = re.search(r'[\u3000](.+)$', course['name'])
    cname = m.group(1) if m else course['name']

    topics = api(f'https://lms.keio.jp/api/v1/courses/{cid}/discussion_topics?per_page=50&order_by=recent_activity')
    if not topics or isinstance(topics, dict) or not topics: continue

    # アナウンス除外、課題タイプのみ
    disc = [t for t in topics if not t.get('is_announcement', False)]
    if not disc: continue

    print(f'■ {cname}')
    for t in disc:
        due = t.get('assignment', {}).get('due_at', '') if t.get('assignment') else ''
        replies = t.get('discussion_subentry_count', 0)
        read = t.get('read_state', '')
        unread = t.get('unread_count', 0)
        icon = '🔴' if unread > 0 else ('✅' if read == 'read' else '○')

        if due:
            try:
                dt = datetime.fromisoformat(due.replace('Z','+00:00'))
                diff = (dt - now).days
                due_label = f'期限切れ({abs(diff)}日前)' if diff < 0 else f'{diff}日後 ({dt.strftime(\"%m/%d\")})'
            except: due_label = due
        else: due_label = '締切なし'

        print(f'  {icon} {t[\"title\"]}')
        print(f'     締切:{due_label}  返信{replies}件  {\"未読あり\" if unread>0 else \"\"}')
    print()
"
```

---

### 「メッセージ」「conversations」「受信箱」
Canvas内メッセージ（受信箱）を表示:

```bash
TOKEN=$(head -1 ~/.env)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/conversations?per_page=20&scope=inbox" \
  | python3 -c "
import json, sys, re
from datetime import datetime, timezone

data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー:', data); sys.exit(1)

if not data:
    print('受信メッセージはありません')
else:
    print(f'受信メッセージ: {len(data)}件\n')
    for conv in data:
        participants = ', '.join([p['name'] for p in conv.get('participants', []) if p.get('name')])
        subject = conv.get('subject', '(件名なし)')
        last_msg = conv.get('last_message', '')
        last_msg = re.sub(r'\s+', ' ', last_msg).strip()[:80]
        date_str = conv.get('last_message_at', '')
        unread = conv.get('unread_count', 0)
        icon = '🔴' if unread > 0 else '○'
        if date_str:
            try:
                dt = datetime.fromisoformat(date_str.replace('Z','+00:00'))
                date_label = dt.strftime('%m/%d %H:%M')
            except: date_label = date_str[:10]
        else: date_label = ''
        print(f'{icon} [{date_label}] {subject}')
        print(f'   From: {participants}')
        print(f'   {last_msg}')
        print()
"
```

---

### 「カレンダー」「calendar」「予定」
今後30日間のカレンダーイベント（課題・試験・授業）を表示:

```bash
TOKEN=$(head -1 ~/.env)

# 全コースのcontext_codes生成
CONTEXT=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('&'.join([f'context_codes[]=course_{c[\"id\"]}' for c in d if isinstance(d,list)]))")

python3 -c "
import json, sys, os, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

token = open(os.path.expanduser('~/.env')).readline().strip()
context = '$CONTEXT'

now = datetime.now(timezone.utc)
end = now + timedelta(days=30)
start_str = now.strftime('%Y-%m-%dT%H:%M:%SZ')
end_str = end.strftime('%Y-%m-%dT%H:%M:%SZ')

# 課題カレンダーイベント
url = f'https://lms.keio.jp/api/v1/calendar_events?type=assignment&start_date={start_str}&end_date={end_str}&{context}&per_page=100'
req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        assignments = json.loads(r.read())
except Exception as e:
    assignments = []

# 通常カレンダーイベント
url2 = f'https://lms.keio.jp/api/v1/calendar_events?type=event&start_date={start_str}&end_date={end_str}&{context}&per_page=100'
req2 = urllib.request.Request(url2, headers={'Authorization': f'Bearer {token}'})
try:
    with urllib.request.urlopen(req2, timeout=20) as r:
        events = json.loads(r.read())
except: events = []

all_events = []
for a in (assignments if isinstance(assignments, list) else []):
    due = a.get('assignment', {}).get('due_at', '') or a.get('end_at', '')
    all_events.append({'title': a.get('title',''), 'date': due, 'type': '課題', 'context': a.get('context_name','')})
for e in (events if isinstance(events, list) else []):
    all_events.append({'title': e.get('title',''), 'date': e.get('start_at',''), 'type': 'イベント', 'context': e.get('context_name','')})

all_events.sort(key=lambda x: x['date'] or 'z')

if not all_events:
    print('今後30日間のイベントはありません')
else:
    print(f'今後30日間のイベント: {len(all_events)}件\n')
    current_date = ''
    for ev in all_events:
        if ev['date']:
            try:
                dt = datetime.fromisoformat(ev['date'].replace('Z','+00:00'))
                date_key = dt.strftime('%m/%d (%a)')
                time_label = dt.astimezone().strftime('%H:%M')
            except:
                date_key = ev['date'][:10]
                time_label = ''
        else:
            date_key = '日付未定'
            time_label = ''

        if date_key != current_date:
            print(f'── {date_key} ──')
            current_date = date_key
        icon = '📝' if ev['type']=='課題' else '📅'
        print(f'  {icon} {ev[\"title\"]}  {time_label}  [{ev[\"context\"]}]')
    print()
"
```

---

### 「ルーブリック」「rubric」
指定した課題のルーブリック（採点基準）を表示。引数に course_id と assignment_id を含めること:

```bash
TOKEN=$(head -1 ~/.env)
ARGS="$ARGUMENTS"

python3 -c "
import re, os, json, urllib.request, sys

args = '$ARGS'
token = open(os.path.expanduser('~/.env')).readline().strip()

# 引数からcourse_idとassignment_idを抽出
nums = re.findall(r'\d+', args)
if len(nums) < 2:
    print('使い方: /klms rubric <course_id> <assignment_id>')
    sys.exit(0)
course_id, assignment_id = nums[0], nums[1]

def api(url):
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())

# 課題詳細取得
try:
    a = api(f'https://lms.keio.jp/api/v1/courses/{course_id}/assignments/{assignment_id}?include[]=rubric_assessment')
except Exception as e:
    print(f'取得失敗: {e}'); sys.exit(1)

print(f'課題: {a[\"name\"]}')
print(f'配点: {a.get(\"points_possible\")}点')
print()

rubric = a.get('rubric', [])
if not rubric:
    print('ルーブリックなし')
else:
    print(f'ルーブリック ({len(rubric)}項目)\n')
    for criterion in rubric:
        pts = criterion.get('points', 0)
        desc = criterion.get('description', '')
        long_desc = criterion.get('long_description', '')
        print(f'【{desc}】 {pts}点')
        if long_desc: print(f'  {long_desc}')
        ratings = criterion.get('ratings', [])
        for r in ratings:
            print(f'  ・{r[\"description\"]} ({r[\"points\"]}点): {r.get(\"long_description\",\"\")}')
        print()
"
```

---

### 「ページ」「pages」
各講義のページ（HTML資料）一覧を表示:

```bash
TOKEN=$(head -1 ~/.env)
COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

echo "$COURSES" | python3 -c "
import json, sys, os, re, urllib.request
from datetime import datetime, timezone

courses = json.load(sys.stdin)
if isinstance(courses, dict): print('エラー'); sys.exit(1)
token = open(os.path.expanduser('~/.env')).readline().strip()

def api(url):
    try:
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())
    except: return None

for course in courses:
    cid = course['id']
    m = re.search(r'[\u3000](.+)$', course['name'])
    cname = m.group(1) if m else course['name']

    pages = api(f'https://lms.keio.jp/api/v1/courses/{cid}/pages?per_page=100&sort=updated_at&order=desc')
    if not pages or isinstance(pages, dict) or not pages: continue

    print(f'■ {cname} ({len(pages)}ページ)')
    for p in pages[:10]:
        updated = p.get('updated_at','')[:10]
        title = p.get('title','')
        slug = p.get('url','')
        print(f'  [{updated}] {title}  /courses/{cid}/pages/{slug}')
    print()
"
```

---

### 「ページ読む」「page read」+ URL またはcourse_id/slug
特定のページ本文を取得して表示:

```bash
TOKEN=$(head -1 ~/.env)
ARGS="$ARGUMENTS"

python3 -c "
import re, os, json, urllib.request, sys

args = '$ARGS'
token = open(os.path.expanduser('~/.env')).readline().strip()

# URL形式: /courses/XXXXX/pages/SLUG
m = re.search(r'courses/(\d+)/pages/([^\s?]+)', args)
if not m:
    print('使い方: /klms ページ読む /courses/<id>/pages/<slug>'); sys.exit(0)
course_id, slug = m.group(1), m.group(2)

req = urllib.request.Request(
    f'https://lms.keio.jp/api/v1/courses/{course_id}/pages/{slug}',
    headers={'Authorization': f'Bearer {token}'}
)
with urllib.request.urlopen(req, timeout=15) as r:
    page = json.loads(r.read())

import html, re as re2
body = page.get('body','') or ''
body_text = re2.sub(r'<[^>]+>', ' ', body)
body_text = html.unescape(re2.sub(r'\s+', '\n', body_text)).strip()

print(f'タイトル: {page[\"title\"]}')
print(f'更新日: {page.get(\"updated_at\",\"\")[:10]}')
print()
print(body_text[:3000])
"
```

---

### 「講義」「courses」「履修」
履修中の講義一覧を表示:

```bash
TOKEN=$(head -1 ~/.env)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー:', data); sys.exit(1)
print(f'履修中の講義: {len(data)}件\n')
for c in data:
    print(f'[{c[\"id\"]}] {c[\"name\"]}')
"
```

---

### 「お知らせ」「announcements」
最近のお知らせを表示:

```bash
TOKEN=$(head -1 ~/.env)
COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('&'.join([f'context_codes[]=course_{c[\"id\"]}' for c in d if isinstance(d, list)]))")

curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/announcements?${COURSES}&per_page=20" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー:', data); sys.exit(1)
print(f'最近のお知らせ: {len(data)}件\n')
for a in data:
    print(f'[{a.get(\"posted_at\",\"\")[:10]}] {a[\"title\"]}')
    print(f'     {a[\"html_url\"]}')
    print()
"
```

---

### 「成績」「grades」
成績一覧を表示:

```bash
TOKEN=$(head -1 ~/.env)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&include[]=total_scores&per_page=100" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー:', data); sys.exit(1)
print('講義別成績\n')
for c in data:
    for e in c.get('enrollments', []):
        score = e.get('computed_current_score')
        grade = e.get('computed_current_grade', '')
        status = f'{score}点 {grade}' if score is not None else '(成績未公開)'
        print(f'{c[\"name\"]}: {status}')
"
```

---

### 「レポート」「report」「slack」または「送信」「通知」を含む引数
課題一覧をSlackに送信する:

```bash
TOKEN=$(head -1 ~/.env)
WEBHOOK=$(grep SLACK_WEBHOOK_URL ~/.env | cut -d= -f2-)

COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

REPORT=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/planner/items?per_page=50" \
  | python3 -c "
import json, sys
from datetime import datetime, timezone

courses_raw = '''$COURSES'''
try:
    courses = json.loads(courses_raw)
    course_map = {str(c['id']): c['name'] for c in courses if isinstance(courses, list)}
except:
    course_map = {}

data = json.load(sys.stdin)
if isinstance(data, dict) and 'errors' in data:
    print('エラー: トークンを確認してください'); sys.exit(1)

items = []
for item in data:
    p = item.get('plannable', {})
    pt = item.get('plannable_type', '')
    due = p.get('due_at', '')
    title = p.get('title', p.get('name', '(タイトル不明)'))
    course_id = str(item.get('course_id', ''))
    course_name = course_map.get(course_id, '')
    points = p.get('points_possible')
    override = item.get('planner_override') or {}
    if not override.get('marked_complete', False):
        items.append({'title': title, 'due': due, 'type': pt, 'course': course_name, 'points': points})

items.sort(key=lambda x: x.get('due') or 'z')
now = datetime.now(timezone.utc)
blocks = [
    {'type': 'header', 'text': {'type': 'plain_text', 'text': 'KLMSレポート', 'emoji': True}},
    {'type': 'context', 'elements': [{'type': 'mrkdwn', 'text': f':clock1: {now.astimezone().strftime(\"%Y/%m/%d %H:%M\")}  |  未完了: *{len(items)}件*'}]},
    {'type': 'divider'}
]

if not items:
    blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': ':white_check_mark: 未完了の課題・予定はありません'}})
else:
    type_icons = {'announcement': ':mega:', 'assignment': ':memo:', 'quiz': ':pencil:', 'discussion_topic': ':speech_balloon:'}
    type_labels = {'announcement': 'お知らせ', 'assignment': '課題', 'quiz': '小テスト', 'discussion_topic': 'ディスカッション'}
    for item in items[:10]:
        due_str = item['due']
        pt = item['type']
        icon = type_icons.get(pt, ':pushpin:')
        label = type_labels.get(pt, pt)
        if due_str:
            try:
                dt = datetime.fromisoformat(due_str.replace('Z', '+00:00'))
                days = (dt - now).days
                if days < 0: due_label = f':red_circle: 期限切れ ({abs(days)}日前)'
                elif days == 0: due_label = f':red_circle: *今日締切* ({dt.astimezone().strftime(\"%H:%M\")})'
                elif days == 1: due_label = f':yellow_circle: *明日締切* ({dt.astimezone().strftime(\"%m/%d %H:%M\")})'
                elif days <= 3: due_label = f':yellow_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
                else: due_label = f':large_green_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
            except: due_label = due_str
        else: due_label = ':white_circle: 締切なし'
        details = []
        if item['course']: details.append(f':school: {item[\"course\"]}')
        details.append(f':label: {label}')
        if item['points'] is not None: details.append(f':star: {item[\"points\"]}点')
        text = f'{icon} *{item[\"title\"]}*\n{due_label}\n' + '　'.join(details)
        blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': text}})
        blocks.append({'type': 'divider'})

print(json.dumps({'blocks': blocks}))
")

echo "$REPORT" | curl -s -X POST "$WEBHOOK" \
  -H 'Content-type: application/json' \
  --data @- \
  | python3 -c "import sys; r=sys.stdin.read().strip(); print('Slack送信成功' if r=='ok' else f'送信結果: {r}')"
```

---

## 実行手順

1. `$ARGUMENTS` に合ったモードのBashコマンドを実行する
2. 出力結果を日本語で整形して表示する
3. エラーが出た場合はトークンの有効期限切れや権限の問題を確認するよう案内する
4. 詳細を見たい課題があれば course_id を使って詳細取得を提案する
