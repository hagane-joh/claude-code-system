"""[M1]科目マスタ の大分類・中分類を確認"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[M1]科目マスタ')
rows=ws.get_all_values()

print("=== M1 全科目（コード・大分類・中分類・科目名） ===")
print(f"{'コード':<12} {'大分類':<20} {'中分類':<25} {'科目名'}")
print("-"*90)
for r in rows[1:]:
    if r[1]:  # 科目コード列(B)
        code=r[1]; large=r[2]; mid=r[3]; name=r[4]
        print(f"{code:<12} {large:<20} {mid:<25} {name}")

# M3 SUMIFS が期待する大分類・中分類
print("\n=== M3 SUMIFS で使用する分類値の存在確認 ===")
expected=[
    ("売上",),
    ("売上原価",),
    ("広告宣伝費","広告費(媒体費)"),
    ("広告宣伝費","変幻支援費"),
    ("広告宣伝費","販促費"),
    ("フルフィルメント費",),
    ("システム費",),
    ("支払手数料",),
    ("R&D費",),
    ("管理費",),
]
all_large=set(r[2] for r in rows[1:] if r[1])
all_mid=set(r[3] for r in rows[1:] if r[1])
for e in expected:
    if len(e)==1:
        found=e[0] in all_large
        print(f"  大分類='{e[0]}': {'✅' if found else '❌ 存在しない'}")
    else:
        found_l=e[0] in all_large; found_m=e[1] in all_mid
        print(f"  大分類='{e[0]}' 中分類='{e[1]}': {'✅' if found_l and found_m else '❌ 要確認'} (large:{found_l}, mid:{found_m})")
