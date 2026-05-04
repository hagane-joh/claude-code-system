"""Step 1-4 追加: 売上・広告費 → [P1]PL(発生) に追記"""
import gspread, re, calendar
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
M1="'[M1]科目マスタ'"

def parse_yen(s):
    s=str(s).replace('¥','').replace(',','').strip()
    try: return int(float(s))
    except: return None

def last_day(ym):
    y,m=int(ym[:4]),int(ym[5:7])
    return f"{ym}-{calendar.monthrange(y,m)[1]:02d}"

def vlookup_row(r,code,label,fa_grp,note):
    return [
        "",last_day(r),code,
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,2,FALSE)),\"\")",
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,3,FALSE)),\"\")",
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,4,FALSE)),\"\")",
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,6,FALSE)),\"\")",
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,7,FALSE)),\"\")",
        f"=IFERROR(IF(C{{r}}=\"\",\"\",VLOOKUP(C{{r}},{M1}!$B:$K,8,FALSE)),\"\")",
        label,"",None,
        f"=IF(AND(K{{r}}<>\"\",L{{r}}<>\"\"),L{{r}}-K{{r}},\"\")",
        fa_grp,note
    ]

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)
    old=ss.worksheet('PL（発生）')
    p1=ss.worksheet('[P1]PL(発生)')
    rows=old.get_all_values()

    # 月次列マッピング (row3)
    hdr=rows[2]
    month_cols={}
    for i,h in enumerate(hdr):
        if re.match(r'\d{4}/\d{2}/\d{2}',h.strip()):
            pts=h.strip().split('/')
            month_cols[i]=f"{pts[0]}-{pts[1].zfill(2)}"

    # 移行マップ: 旧PL行番号 → (科目コード, 科目名ラベル, 財務会計照合グループ)
    SALES_MAP = {
        41: ("A-001","ECグロス売上","純売上高",""),
        42: ("A-002","ディスカウント","純売上高","控除項目(マイナス値)"),
        43: ("A-003","返品","純売上高","控除項目(マイナス値)"),
        44: ("A-004","国内ECネット売上","純売上高",""),
        46: ("A-005","配送料(顧客負担)","純売上高",""),
        77: ("A-008","POPUP売上(百貨店)","純売上高","旧:百貨店・セレクト売上"),
        89: ("A-010","卸売上","純売上高","旧:セレクト売上"),
        97: ("A-011","その他売上","純売上高",""),
        149:("E1-001","広告費/Meta広告(国内)[要内訳分解]","広告宣伝費","旧:広告費合計。Meta/Google/海外への分解必要"),
    }

    # 現在のP1最終行取得
    existing=p1.get_all_values()
    last_row=max((i+1 for i,r in enumerate(existing) if any(c.strip() for c in r)),default=1)
    print(f"[P1]現在の最終データ行: {last_row}")

    records=[]
    for row_num,(code,label,fa_grp,note) in sorted(SALES_MAP.items()):
        src=rows[row_num-1]
        for idx,ym in sorted(month_cols.items()):
            v=parse_yen(src[idx]) if idx<len(src) else None
            if v is None or v==0: continue
            r_sheet=last_row+len(records)+1
            rec=vlookup_row(ym,code,label,fa_grp,f"【移行】旧PL(発生) {note}" if note else "【移行】旧PL(発生)より")
            rec[0]=ym
            rec[1]=last_day(ym)
            rec[3]=rec[3].replace("{r}",str(r_sheet))
            rec[4]=rec[4].replace("{r}",str(r_sheet))
            rec[5]=rec[5].replace("{r}",str(r_sheet))
            rec[6]=rec[6].replace("{r}",str(r_sheet))
            rec[7]=rec[7].replace("{r}",str(r_sheet))
            rec[8]=rec[8].replace("{r}",str(r_sheet))
            rec[11]=v
            rec[12]=rec[12].replace("{r}",str(r_sheet))
            records.append(rec)

    records.sort(key=lambda r:(r[0],r[2]))
    # 行番号を確定させる (ソート後に再割り当て)
    for i,rec in enumerate(records):
        r_sheet=last_row+i+1
        rec[3]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,2,FALSE)),\"\")"
        rec[4]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,3,FALSE)),\"\")"
        rec[5]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,4,FALSE)),\"\")"
        rec[6]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,6,FALSE)),\"\")"
        rec[7]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,7,FALSE)),\"\")"
        rec[8]=f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,8,FALSE)),\"\")"
        rec[12]=f"=IF(AND(K{r_sheet}<>\"\",L{r_sheet}<>\"\"),L{r_sheet}-K{r_sheet},\"\")"

    start=last_row+1
    end=last_row+len(records)
    p1.update(range_name=f"A{start}:O{end}",values=records,value_input_option="USER_ENTERED")
    print(f"✅ [P1]に売上・広告費 {len(records)}行追記 (行{start}〜{end})")

if __name__=="__main__":
    main()
