"""B-001の誤更新を旧PL値に戻す（Matrixify原価データは不完全なため）"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

# 誤更新した値と正しい旧PL値
# (シート行, 年月, 誤更新値, 旧PL正値)
REVERT_MAP = {
    348: ('2025-10', 3359597,  3808427),   # 差¥450K → 旧PLに戻す
    360: ('2025-11', 2461319,  3313036),   # 差¥850K → 旧PLに戻す
    371: ('2025-12', 173173,   3823545),   # 差¥3.6M → 旧PLに戻す（明らかな欠損）
    383: ('2026-01', 63646,    5424106),   # 差¥5.4M → 旧PLに戻す
    396: ('2026-02', 48779,    3557813),   # 差¥3.5M → 旧PLに戻す
    408: ('2026-03', 97312,    2442968),   # 差¥2.3M → 旧PLに戻す
    414: ('2026-04', 93696,    246492),    # 差¥150K → 旧PLに戻す（旧PLは暫定値の可能性）
}

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
p1=ss.worksheet('[P1]PL(発生)')

print("=== B-001 旧PL値に復元 ===")
for row,(ym,wrong,correct) in REVERT_MAP.items():
    p1.update(range_name=f"L{row}",values=[[correct]],value_input_option="USER_ENTERED")
    p1.update(range_name=f"O{row}",values=[["【移行】旧PL(発生)より。Matrixify原価は不完全のため旧PL値を使用"]],value_input_option="RAW")
    print(f"  行{row} {ym}: ¥{wrong:,} → ¥{correct:,} (復元)")

print("\n✅ 復元完了")
print("\n注記: Matrixify Line:Variant Costは2025-12以降の商品で未設定SKUが多く、")
print("      月次COGSの信頼できるソースは旧PL(発生)行117の入力値です。")
print("      正確なCOGSは加藤さん・比企さんに月次確認が必要です。")
