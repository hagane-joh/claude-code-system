"""[Raw]事前費用 詳細確認"""
import gspread
from google.oauth2.service_account import Credentials
import re

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[Raw]事前費用')
rows=ws.get_all_values()

# 変幻支払いの内容確認
print("=== 変幻支払い ===")
for r in rows[1:]:
    if r[5]=='変幻支払い':
        print(r[2], r[4], r[8])

print("\n=== その他マーケ販促費 ===")
for r in rows[1:]:
    if r[5]=='その他マーケ販促費':
        print(r[2], r[4], r[8])

print("\n=== 製造費（サンプル以外） ===")
for r in rows[1:]:
    if r[5]=='製造費':
        print(r[2], r[4], r[8][:40])

print("\n=== 全項目×支出内容 詳細 ===")
from collections import defaultdict
grps=defaultdict(list)
for r in rows[1:]:
    if r[5] and r[5] not in ('','カード引き落とし','立替金'):
        key=r[5]
        content=r[8]
        grps[key].append(content)
for k,vs in sorted(grps.items()):
    uniq=list(dict.fromkeys(vs))
    print(f"  {k}: {uniq[:10]}")

print("\n=== 期間（発生日）の範囲 ===")
dates=[r[2] for r in rows[1:] if r[2] and re.match(r'\d{4}/\d{2}',r[2])]
print(f"最小: {min(dates)}, 最大: {max(dates)}, 件数: {len(dates)}")
