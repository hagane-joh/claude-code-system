"""[P1]シート拡張 + Matrixify vs 旧PL B-001 比較・更新判断"""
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

    p1=ss.worksheet('[P1]PL(発生)')

    # --- 1. シートを1200行に拡張 ---
    sid=p1.id
    ss.batch_update({"requests":[{
        "appendDimension":{
            "sheetId":sid,
            "dimension":"ROWS",
            "length":600  # 600行追加
        }
    }]})
    print("✅ [P1]に600行追加 (合計1213行)")

    # --- 2. Matrixify から月次原価を取得 ---
    mws=ss.worksheet('[Raw]Matrixify')
    print("Matrixify 読み込み中...")
    data=mws.get("A58000:O68281")
    matrixify_cogs=defaultdict(float)
    for r in data:
        if len(r)<15: continue
        date_str=r[14].strip()
        cost_str=r[13].strip()
        status=r[9].strip()
        if not re.match(r'\d{4}/\d{2}',date_str): continue
        parts=date_str.split('/')
        ym=f"{parts[0]}-{parts[1].zfill(2)}"
        if ym<'2025-10': continue
        if not cost_str: continue
        try: cost=float(cost_str.replace(',',''))
        except: continue
        if cost==0: continue
        if status in ('paid','partially_refunded'):
            matrixify_cogs[ym]+=cost

    print(f"\n=== Matrixify 月次原価 ===")
    for ym in sorted(matrixify_cogs):
        print(f"  {ym}: ¥{int(matrixify_cogs[ym]):,}")

    # --- 3. [P1] 既存B-001データを読み取り ---
    existing=p1.get_all_values()
    print(f"\n[P1]現在行数: {len(existing)}")

    # B-001の行番号・年月・実績額を取得
    b001_rows={}  # ym → (row_idx_0based, amount)
    for i,r in enumerate(existing):
        if len(r)>11 and r[2]=='B-001' and r[0]:
            try:
                amt=int(float(str(r[11]).replace(',','').replace('¥',''))) if r[11] else 0
            except:
                amt=0
            b001_rows[r[0]]=(i,amt)

    print(f"\n=== 旧PL B-001 vs Matrixify 比較 ===")
    print(f"{'年月':<10} {'旧PL(R5〜R6移行)':<20} {'Matrixify':<15} {'差額'}")
    for ym in sorted(set(list(b001_rows.keys())+list(matrixify_cogs.keys()))):
        old_amt=b001_rows.get(ym,(None,0))[1]
        mty_amt=int(matrixify_cogs.get(ym,0))
        diff=mty_amt-old_amt if old_amt else 0
        flag="⚠️ 要更新" if mty_amt>0 and old_amt>0 and abs(diff)>100000 else ""
        print(f"  {ym:<10} ¥{old_amt:>15,}  ¥{mty_amt:>12,}  差{diff:>+12,} {flag}")

    # --- 4. Matrixifyデータで既存B-001を更新（有意な差異がある場合） ---
    # 方針: 既存行のL列（実績額）を上書き + O列（備考）更新
    UPDATE_THRESHOLD=100000  # 10万円以上の差異は更新
    updates=[]
    for ym,(row_idx,old_amt) in b001_rows.items():
        if ym not in matrixify_cogs: continue
        mty_amt=int(matrixify_cogs[ym])
        if mty_amt==0: continue
        if abs(mty_amt-old_amt)<UPDATE_THRESHOLD: continue
        sheet_row=row_idx+1  # 1-indexed
        updates.append({
            'row': sheet_row,
            'ym': ym,
            'old': old_amt,
            'new': mty_amt,
        })

    if updates:
        print(f"\n=== B-001 実績額 更新 ({len(updates)}行) ===")
        for u in updates:
            print(f"  行{u['row']} {u['ym']}: ¥{u['old']:,} → ¥{u['new']:,}")
            # L列（実績額）を更新
            p1.update(range_name=f"L{u['row']}",values=[[u['new']]],value_input_option="USER_ENTERED")
            # O列（備考）を更新
            p1.update(range_name=f"O{u['row']}",values=[[f"【Matrixify更新】旧PL移行値から更新"]],value_input_option="RAW")
        print("✅ B-001 実績額 更新完了")
    else:
        print("\n更新対象なし")

    # --- 5. 新規月（P1未存在）の追記 ---
    last_row=max((i+1 for i,r in enumerate(existing) if any(c.strip() for c in r)),default=1)
    new_records=[]
    for ym in sorted(matrixify_cogs):
        if ym in b001_rows: continue  # 既存ありスキップ
        cogs=int(matrixify_cogs[ym])
        r_sheet=last_row+len(new_records)+1
        new_records.append([
            ym, last_day(ym), "B-001",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,2,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,3,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,4,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,6,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,7,FALSE)),\"\")",
            f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,8,FALSE)),\"\")",
            "Matrixify集計 国内EC売上原価","",cogs,
            f"=IF(AND(K{r_sheet}<>\"\",L{r_sheet}<>\"\"),L{r_sheet}-K{r_sheet},\"\")",
            "売上原価","【Matrixify集計】Line: Variant Cost 月次合計",
        ])

    if new_records:
        for i,rec in enumerate(new_records):
            r=last_row+i+1
            rec[3]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,2,FALSE)),\"\")"
            rec[4]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,3,FALSE)),\"\")"
            rec[5]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,4,FALSE)),\"\")"
            rec[6]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,6,FALSE)),\"\")"
            rec[7]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,7,FALSE)),\"\")"
            rec[8]=f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,8,FALSE)),\"\")"
            rec[12]=f"=IF(AND(K{r}<>\"\",L{r}<>\"\"),L{r}-K{r},\"\")"
        start=last_row+1
        end=last_row+len(new_records)
        p1.update(range_name=f"A{start}:O{end}",values=new_records,value_input_option="USER_ENTERED")
        print(f"\n✅ 新規B-001追記: {len(new_records)}行 (行{start}〜{end})")

if __name__=="__main__":
    main()
