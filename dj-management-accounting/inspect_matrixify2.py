"""Matrixify 原価データの範囲確認"""
import gspread, re
from google.oauth2.service_account import Credentials
from collections import defaultdict

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[Raw]Matrixify')

# 全行読み込みは重い (68K行) のでバッチで確認
# まず行55987近辺を確認
print("=== 行55980〜55995 (Variant Cost が始まるあたり) ===")
sample=ws.get(f"A55980:O55995")
for i,r in enumerate(sample,start=55980):
    print(f"行{i}: cost={r[13] if len(r)>13 else 'N/A'} | date={r[14] if len(r)>14 else 'N/A'} | status={r[9] if len(r)>9 else 'N/A'} | sku={r[11] if len(r)>11 else 'N/A'} | price={r[4] if len(r)>4 else 'N/A'}")

# R7期(2025-10以降)のデータがある行範囲を特定
# 日付列14 (O) = YYYY/MM/DD 形式
print("\n=== R7期データの行範囲（サンプル確認）===")
# 行55987から1000行サンプル
sample2=ws.get("A55987:O57000")
r7_rows=[]
for r in sample2:
    if len(r)>14 and r[14]:
        d=r[14].strip()
        if d.startswith('2025/10') or d.startswith('2025/11') or d.startswith('2025/12') \
           or d.startswith('2026/'):
            r7_rows.append(r)
print(f"2025-10以降の行数（サンプル1013行中）: {len(r7_rows)}")
if r7_rows:
    print("先頭5行:")
    for r in r7_rows[:5]:
        cost=r[13] if len(r)>13 else ""
        print(f"  date={r[14]}, cost={cost}, sku={r[11] if len(r)>11 else ''}, status={r[9] if len(r)>9 else ''}")
