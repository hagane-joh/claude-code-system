"""[M3]正常化EBITDA の #NAME?/#ERROR! セルを修正（RAW入力で上書き）"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
ws=ss.worksheet('[M3]正常化EBITDA')

# A列のラベル修正: + で始まるとSheetsが数式と解釈するため ＋（全角）に変換
label_fixes = {
    "A18": "＋減価償却費",
    "A22": "＋成長支援フィー加算戻し",
    "A23": "＋広告費/Meta広告(海外)",
    "A24": "＋販促費/撮影費",
    "A25": "＋変幻支援費/ショールーム",
    "A26": "＋変幻支援費/WWD掲載料",
    "A27": "＋M&A関連費用",
    "A28": "±変幻支援費フィー分",  # ± も念のため確認
}

# C列の説明文修正: = で始まるとSheetsが数式と解釈するため「→」に置換
logic_fixes = {
    "C4":  "→ 売上高 − 売上原価",
    "C5":  "→ 売上総利益 ÷ 売上高",
    "C15": "→ SUM(広告費〜管理費)",
    "C17": "→ 売上総利益 − 販管費合計",
    "C19": "→ EBIT ＋ 減価償却費",
    "C29": "→ SUM(行22〜28)",
    "C30": "→ EBITDA ＋ 正常化調整合計",
    "C31": "→ 正常化EBITDA ÷ 売上高",
}

all_fixes = {**label_fixes, **logic_fixes}

for cell, val in sorted(all_fixes.items()):
    ws.update(range_name=cell, values=[[val]], value_input_option="RAW")
    print(f"  {cell} → {val}")

print(f"\n✅ {len(all_fixes)}セル修正完了")
