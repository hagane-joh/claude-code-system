"""MatrixifyからR7期(2025-10〜)の売上原価を集計して[P1]に書き込む"""
import gspread, re, calendar
from google.oauth2.service_account import Credentials
from collections import defaultdict

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
M1="'[M1]科目マスタ'"

def last_day(ym):
    y,m=int(ym[:4]),int(ym[5:7])
    return f"{ym}-{calendar.monthrange(y,m)[1]:02d}"

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    mws=ss.worksheet('[Raw]Matrixify')

    # R7期開始行は約59500〜 (2025-09末), 実際には60000あたりから2025-10
    # 行58000〜68281を読み込む（約10K行）
    print("Matrixify 行58000〜68281 を読み込み中...")
    data=mws.get("A58000:O68281")
    print(f"  取得行数: {len(data)}")

    # 月次原価集計 (paid + partially_refunded のみ)
    # date列=14(O), cost列=13(N), status列=9(J), sku列=11(L)
    monthly_cogs=defaultdict(float)
    monthly_refund=defaultdict(float)
    skipped_status=defaultdict(int)

    for i,r in enumerate(data):
        if len(r)<15: continue
        date_str=r[14].strip()   # O: 日付 YYYY/MM/DD
        cost_str=r[13].strip()   # N: Line: Variant Cost
        status=r[9].strip()      # J: Payment Status
        sku=r[11].strip()        # L: Line: SKU

        # 日付が有効かつR7期
        if not re.match(r'\d{4}/\d{2}',date_str): continue
        parts=date_str.split('/')
        ym=f"{parts[0]}-{parts[1].zfill(2)}"
        if ym<'2025-10': continue   # R7期より前はスキップ

        # 原価が空またはゼロはスキップ（配送行・ギフト行等）
        if not cost_str: continue
        try:
            cost=float(cost_str.replace(',',''))
        except:
            continue
        if cost==0: continue

        if status in ('paid','partially_refunded'):
            monthly_cogs[ym]+=cost
        elif status=='refunded':
            monthly_refund[ym]+=cost  # 返品分（参考）
        else:
            skipped_status[status]+=1

    print(f"\n=== 月次売上原価(Matrixify集計) ===")
    months_found=sorted(monthly_cogs.keys())
    total=0
    for ym in months_found:
        cogs=int(monthly_cogs[ym])
        refund=int(monthly_refund.get(ym,0))
        print(f"  {ym}: ¥{cogs:,}  (返品除外参考: ¥{refund:,})")
        total+=cogs
    print(f"  合計: ¥{total:,}")
    if skipped_status:
        print(f"  スキップステータス: {dict(skipped_status)}")

    if not months_found:
        print("  → データなし。処理を終了します。")
        return

    # [P1]に書き込む
    # 既存のB-001行を確認（重複を避けるため）
    p1=ss.worksheet('[P1]PL(発生)')
    existing=p1.get_all_values()
    last_row=max((i+1 for i,r in enumerate(existing) if any(c.strip() for c in r)),default=1)
    print(f"\n[P1]現在の最終行: {last_row}")

    # 既存B-001行のym一覧
    existing_b001_yms=set()
    for r in existing[1:]:
        if len(r)>2 and r[2]=='B-001' and r[0]:
            existing_b001_yms.add(r[0])
    print(f"既存B-001の年月: {sorted(existing_b001_yms)}")

    records=[]
    for ym in months_found:
        if ym in existing_b001_yms:
            print(f"  {ym} B-001: 既存データあり → スキップ（上書きしない）")
            continue
        cogs=int(monthly_cogs[ym])
        r_sheet=last_row+len(records)+1
        records.append([
            ym, last_day(ym), "B-001",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,2,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,3,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,4,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,6,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,7,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,8,FALSE)),\"\")",
            "Matrixify集計 国内EC売上原価",
            "",      # K: 予測額
            cogs,    # L: 実績額
            f"=IF(AND(K{r_sheet}<>\"\",L{r_sheet}<>\"\"),L{r_sheet}-K{r_sheet},\"\")",
            "売上原価",  # N: fa_grp
            "【Matrixify移行】Line: Variant Cost 月次集計",
        ])

    # ソート後に行番号再割り当て
    records.sort(key=lambda r:(r[0],r[2]))
    for i,rec in enumerate(records):
        r=last_row+i+1
        rec[3]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,2,FALSE)),\"\")"
        rec[4]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,3,FALSE)),\"\")"
        rec[5]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,4,FALSE)),\"\")"
        rec[6]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,6,FALSE)),\"\")"
        rec[7]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,7,FALSE)),\"\")"
        rec[8]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,8,FALSE)),\"\")"
        rec[12]=f"=IF(AND(K{r}<>\"\",L{r}<>\"\"),L{r}-K{r},\"\")"

    if records:
        start=last_row+1
        end=last_row+len(records)
        p1.update(range_name=f"A{start}:O{end}",values=records,value_input_option="USER_ENTERED")
        print(f"\n✅ [P1]に B-001 Matrixify集計 {len(records)}行追記 (行{start}〜{end})")
    else:
        print("\n新規追記なし（全月既存データあり）")

if __name__=="__main__":
    main()
