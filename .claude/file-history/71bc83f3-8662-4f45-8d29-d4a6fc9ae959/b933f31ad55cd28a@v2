"""[M3]正常化EBITDA の現在値を確認"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[M3]正常化EBITDA')
rows=ws.get_all_values()

print(f"行数: {len(rows)}, 列数: {len(rows[0]) if rows else 0}")
print("\n=== 全行出力 ===")
for i,r in enumerate(rows,start=1):
    print(f"行{i}: {r}")
