"""[Raw]事前費用 の構造を確認"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[Raw]事前費用')
rows=ws.get_all_values()

print(f"総行数: {len(rows)}")
print(f"\n=== ヘッダー行 ===")
if rows: print(rows[0])
print(f"\n=== サンプル（行2〜10） ===")
for r in rows[1:10]:
    print(r)
print(f"\n=== 支出内容の種類（ユニーク、50件まで） ===")
if len(rows)>1:
    # 支出内容が何列目かを特定
    hdr=rows[0]
    print("列名:", hdr)
    content_cols=[i for i,h in enumerate(hdr) if '支出' in h or '摘要' in h or '内容' in h or '項目' in h]
    print(f"支出内容候補列: {content_cols}")
    for ci in content_cols:
        vals=set(r[ci] for r in rows[1:] if ci<len(r) and r[ci])
        print(f"  列{ci}({hdr[ci]}): {sorted(vals)[:50]}")
