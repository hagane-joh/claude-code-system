"""[P1]データの大分類・B-001整合性確認"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
cl=gspread.authorize(creds)
ss=cl.open_by_key(SPREADSHEET_ID)
p1=ss.worksheet('[P1]PL(発生)')

# A〜N列まで最初の620行を読み込み
print("Reading [P1] data (rows 1-620)...")
rows=p1.get("A1:N620")
print(f"取得行数: {len(rows)}")

# B-001行の確認
print("\n=== B-001 行サンプル ===")
print(f"{'行':<6} {'A(年月)':<12} {'C(コード)':<10} {'D(大分類)':<15} {'E(中分類)':<12} {'L(実績額)'}")
print("-"*80)
b001_rows=[]
for i,r in enumerate(rows,start=1):
    if len(r)>2 and r[2]=='B-001':
        b001_rows.append((i,r))
        if i<=450:  # R7期前後のデータ
            d=r[3] if len(r)>3 else ''
            e=r[4] if len(r)>4 else ''
            l=r[11] if len(r)>11 else ''
            print(f"行{i:<5} {r[0]:<12} {r[2]:<10} {d:<15} {e:<12} {l}")

print(f"\nB-001総行数: {len(b001_rows)}")

# D列の値がC列と一致しているか確認（VLOOKUPの整合性）
print("\n=== C列コードとD列大分類の整合性チェック（不一致行のみ） ===")
M1_EXPECTED = {
    'A': '売上', 'B': '売上原価', 'C': '製造費', 'D': 'B/S棚卸・前払金',
    'E1': '広告宣伝費', 'E2': '広告宣伝費', 'E3': '広告宣伝費',
    'F': 'フルフィルメント費', 'G': 'システム費', 'G2': '支払手数料',
    'H': 'R&D費', 'I': '管理費', 'J': '営業外損益',
    'K': '特別損益', 'L': '税金等', 'M': 'PL対象外'
}
mismatch_count=0
for i,r in enumerate(rows[1:],start=2):
    if len(r)<4 or not r[2] or not r[3]: continue
    code=r[2]; d_col=r[3]
    # コードのプレフィックスで期待大分類を推定
    prefix=code.split('-')[0]
    expected=M1_EXPECTED.get(prefix,'?')
    if expected!='?' and d_col and d_col!=expected:
        print(f"  行{i}: code={code}, D列={d_col}, 期待={expected} ← 不一致！")
        mismatch_count+=1
        if mismatch_count>20:
            print("  ...(以後省略)")
            break

if mismatch_count==0:
    print("  不一致なし ✅")
else:
    print(f"\n不一致合計: {mismatch_count}行")

# 月次原価集計（M3のSUMIFSと同じロジック）
print("\n=== D列='売上原価' の月次集計 ===")
from collections import defaultdict
cogs_by_month=defaultdict(float)
for i,r in enumerate(rows[1:],start=2):
    if len(r)<12: continue
    if r[3]!='売上原価': continue
    ym=r[0]
    try:
        amt=float(str(r[11]).replace(',','').replace('¥','')) if r[11] else 0
    except: amt=0
    cogs_by_month[ym]+=amt
print(f"{'年月':<12} {'売上原価'}")
for ym in sorted(cogs_by_month):
    print(f"  {ym}: ¥{int(cogs_by_month[ym]):,}")
print(f"  合計: ¥{int(sum(cogs_by_month.values())):,}")
