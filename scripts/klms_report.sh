#!/bin/bash
# KLMS enhanced daily report: assignments + quizzes + submissions

TOKEN=$(head -1 ~/.env)
WEBHOOK=$(grep SLACK_WEBHOOK_URL ~/.env | cut -d= -f2-)

COURSES=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses?enrollment_state=active&per_page=100")

PLANNER=$(curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/planner/items?per_page=50")

python3 -c "
import json, sys, os, urllib.request
from datetime import datetime, timezone

token = open(os.path.expanduser('~/.env')).readline().strip()
courses_raw = '''$COURSES'''
planner_raw = '''$PLANNER'''

try:
    courses = json.loads(courses_raw)
    course_map = {str(c['id']): c['name'] for c in courses if isinstance(courses, list)}
except:
    course_map = {}

try:
    planner = json.loads(planner_raw)
except:
    planner = []

now = datetime.now(timezone.utc)

def api(url):
    try:
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())
    except: return None

# ─── プランナーアイテム（課題・ディスカッション） ───
items = []
if isinstance(planner, list):
    for item in planner:
        p = item.get('plannable', {})
        pt = item.get('plannable_type', '')
        due = p.get('due_at', '')
        title = p.get('title', p.get('name', '(タイトル不明)'))
        course_id = str(item.get('course_id', ''))
        points = p.get('points_possible')
        override = item.get('planner_override') or {}
        if not override.get('marked_complete', False):
            items.append({'title': title, 'due': due, 'type': pt, 'course': course_map.get(course_id,''), 'points': points})

items.sort(key=lambda x: x.get('due') or 'z')

# ─── 小テスト収集 ───
quizzes = []
if isinstance(courses, list):
    for course in courses:
        cid = course['id']
        import re
        m = re.search(r'[\u3000](.+)$', course['name'])
        cname = m.group(1) if m else course['name']
        qlist = api(f'https://lms.keio.jp/api/v1/courses/{cid}/quizzes?per_page=100')
        if not qlist or isinstance(qlist, dict): continue
        for q in qlist:
            due = q.get('due_at','')
            if due:
                try:
                    dt = datetime.fromisoformat(due.replace('Z','+00:00'))
                    if (dt - now).days < 0: continue  # 期限切れは除外
                except: pass
            # 提出状況確認
            subs = api(f'https://lms.keio.jp/api/v1/courses/{cid}/quizzes/{q[\"id\"]}/submissions?per_page=5')
            sub_list = subs.get('quiz_submissions',[]) if isinstance(subs,dict) else []
            submitted = any(s.get('workflow_state')=='complete' for s in sub_list)
            if not submitted:
                quizzes.append({'title': q['title'], 'due': due, 'course': cname, 'pts': q.get('points_possible','')})

quizzes.sort(key=lambda x: x.get('due') or 'z')

# ─── Block Kit 生成 ───
blocks = [
    {'type': 'header', 'text': {'type': 'plain_text', 'text': 'KLMSデイリーレポート', 'emoji': True}},
    {'type': 'context', 'elements': [{'type': 'mrkdwn', 'text': f':clock1: {now.astimezone().strftime(\"%Y/%m/%d %H:%M\")}  |  未完了課題: *{len(items)}件*  小テスト未受験: *{len(quizzes)}件*'}]},
    {'type': 'divider'}
]

type_icons = {'assignment': ':memo:', 'quiz': ':pencil:', 'discussion_topic': ':speech_balloon:', 'announcement': ':mega:'}
type_labels = {'assignment': '課題', 'quiz': '小テスト', 'discussion_topic': 'ディスカッション', 'announcement': 'お知らせ'}

# 課題セクション
if items:
    blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': '*:memo: 未完了の課題・予定*'}})
    for item in items[:8]:
        due_str = item['due']
        pt = item['type']
        icon = type_icons.get(pt, ':pushpin:')
        label = type_labels.get(pt, pt)
        if due_str:
            try:
                dt = datetime.fromisoformat(due_str.replace('Z','+00:00'))
                days = (dt - now).days
                if days < 0: due_label = f':red_circle: 期限切れ ({abs(days)}日前)'
                elif days == 0: due_label = f':red_circle: *今日締切* ({dt.astimezone().strftime(\"%H:%M\")})'
                elif days == 1: due_label = f':yellow_circle: *明日締切* ({dt.astimezone().strftime(\"%m/%d %H:%M\")})'
                elif days <= 3: due_label = f':yellow_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
                else: due_label = f':large_green_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
            except: due_label = due_str
        else: due_label = ':white_circle: 締切なし'
        details = []
        if item['course']:
            import re
            m = re.search(r'[\u3000](.+)$', item['course'])
            short = m.group(1) if m else item['course']
            details.append(f':school: {short}')
        details.append(f':label: {label}')
        if item['points'] is not None: details.append(f':star: {item[\"points\"]}点')
        text = f'{icon} *{item[\"title\"]}*\n{due_label}\n' + '　'.join(details)
        blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': text}})
        blocks.append({'type': 'divider'})
else:
    blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': ':white_check_mark: 未完了の課題はありません'}})
    blocks.append({'type': 'divider'})

# 小テストセクション
if quizzes:
    blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': '*:pencil: 未受験の小テスト*'}})
    for q in quizzes[:5]:
        due_str = q['due']
        if due_str:
            try:
                dt = datetime.fromisoformat(due_str.replace('Z','+00:00'))
                days = (dt - now).days
                if days == 0: due_label = f':red_circle: *今日締切* ({dt.astimezone().strftime(\"%H:%M\")})'
                elif days == 1: due_label = f':yellow_circle: *明日締切*'
                elif days <= 3: due_label = f':yellow_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
                else: due_label = f':large_green_circle: {days}日後 ({dt.astimezone().strftime(\"%m/%d\")})'
            except: due_label = due_str
        else: due_label = ':white_circle: 締切なし'
        pts_label = f' :star: {q[\"pts\"]}点' if q['pts'] else ''
        text = f':pencil: *{q[\"title\"]}*\n{due_label}\n:school: {q[\"course\"]}{pts_label}'
        blocks.append({'type': 'section', 'text': {'type': 'mrkdwn', 'text': text}})
        blocks.append({'type': 'divider'})

print(json.dumps({'blocks': blocks}))
" | curl -s -X POST "$WEBHOOK" \
  -H 'Content-type: application/json' \
  --data @-
