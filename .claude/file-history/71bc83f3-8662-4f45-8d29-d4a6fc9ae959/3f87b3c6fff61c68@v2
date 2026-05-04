"""[Raw]Matrixify の構造確認"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[Raw]Matrixify')
rows=ws.get_all_values()

print(f"総行数: {len(rows)}")
print(f"\n=== ヘッダー ===")
if rows: print(rows[0])
print(f"\n=== サンプル（行2〜6） ===")
for r in rows[1:6]:
    print(r)

# 列名とデータ型を推定
if len(rows)>1:
    hdr=rows[0]
    print(f"\n=== 列名一覧（{len(hdr)}列） ===")
    for i,h in enumerate(hdr):
        sample=rows[1][i] if i<len(rows[1]) else ""
        print(f"  [{i}]{h}: {sample[:50]}")

# 年月列を探す
import re
date_cols=[i for i,h in enumerate(hdr) if re.search(r'日付|date|Date|Created|month|Month|Order',h,re.I)]
print(f"\n日付候補列: {[(i,hdr[i]) for i in date_cols]}")

# 金額列を探す
amount_cols=[i for i,h in enumerate(hdr) if re.search(r'原価|cost|Cost|Price|金額|Amount',h,re.I)]
print(f"金額候補列: {[(i,hdr[i]) for i in amount_cols]}")
