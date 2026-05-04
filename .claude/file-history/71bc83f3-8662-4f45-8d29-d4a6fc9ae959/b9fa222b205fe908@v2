"""Matrixify R7期データ位置の特定＋原価集計"""
import gspread, re
from google.oauth2.service_account import Credentials
from collections import defaultdict

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[Raw]Matrixify')

# 行数と終端確認
total=68281
print(f"総行数: {total}")

# 後半データ(行60000〜)を確認
print("\n=== 行60000〜60010 ===")
s=ws.get("A60000:O60010")
for i,r in enumerate(s,start=60000):
    print(f"行{i}: date={r[14] if len(r)>14 else '?'} cost={r[13] if len(r)>13 else '?'} status={r[9] if len(r)>9 else '?'} sku={r[11] if len(r)>11 else '?'}")

print("\n=== 行65000〜65010 ===")
s2=ws.get("A65000:O65010")
for i,r in enumerate(s2,start=65000):
    print(f"行{i}: date={r[14] if len(r)>14 else '?'} cost={r[13] if len(r)>13 else '?'} status={r[9] if len(r)>9 else '?'}")

print("\n=== 行68270〜68281 (末尾) ===")
s3=ws.get("A68270:O68281")
for i,r in enumerate(s3,start=68270):
    print(f"行{i}: date={r[14] if len(r)>14 else '?'} cost={r[13] if len(r)>13 else '?'} status={r[9] if len(r)>9 else '?'}")
