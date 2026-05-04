"""[Raw]事前費用 → [P2]PL(入出金) データ移行"""
import gspread, re, calendar
from google.oauth2.service_account import Credentials
from datetime import datetime

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
M1="'[M1]科目マスタ'"

def parse_yen(s):
    s=str(s).replace('¥','').replace(',','').strip()
    try: return int(float(s))
    except: return None

def parse_date(s):
    """2025/06/30 or 2026/2/28 → (ym='2025-06', date='2025-06-30')"""
    s=s.strip()
    if not s: return None,None
    try:
        # Handle various formats
        parts=s.split('/')
        if len(parts)==3:
            y,m,d=int(parts[0]),int(parts[1]),int(parts[2])
            return f"{y}-{m:02d}", f"{y}-{m:02d}-{d:02d}"
    except:
        pass
    return None,None

def map_code(item, content):
    """項目+支出内容 → (科目コード, fa_group)"""
    item=item.strip()
    content=content.strip()

    if item=='広告費':
        if '広告国内' in content: return ('E1-001','広告宣伝費')
        if '広告越境' in content: return ('E1-003','広告宣伝費')
        if '支援' in content:    return ('E2-001','事業成長支援費')
        if 'カツコ' in content:  return ('G-002','管理諸費')
        return ('E1-001','広告宣伝費')

    if item=='ECシステム運用費':
        if 'カツコ' in content:    return ('G-002','管理諸費')
        if 'リカスタマ' in content: return ('G-001','管理諸費')
        return ('G-003','管理諸費')

    if item=='フルフィルメント管理費':
        if 'HYP' in content:                            return ('F-002','発送配達費')
        if 'ECMS' in content or 'ＥＣＭＳ' in content: return ('F-003','発送配達費')
        return ('F-001','発送配達費')

    if item=='変幻支払い':
        return ('E2-008','事業成長支援費')

    if item=='製造費':          return ('C-001','売上原価')
    if item=='サンプル製造費':  return ('C-002','研究開発費')
    if item=='役員報酬':        return ('I-001','役員報酬')
    if item=='撮影費':          return ('E3-001','販売促進費')
    if item=='地代家賃':        return ('I-006','地代家賃')
    if item=='通信費':          return ('I-005','通信交通費')
    if item=='交通費':          return ('I-004','旅費交通費')
    if item=='租税公課':        return ('I-013','租税公課')
    if item=='雑費':            return ('I-014','雑費')
    if item=='関税':            return ('F-004','発送配達費')
    if item=='その他マーケ販促費': return ('E3-005','販売促進費')
    if item=='カード引き落とし': return ('M-001','PL対象外')
    if item=='立替金':           return ('M-002','PL対象外')

    return (None, '')

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    raw=ss.worksheet('[Raw]事前費用')
    rows=raw.get_all_values()
    p2=ss.worksheet('[P2]PL(入出金)')

    # ヘッダー列番号
    # [0]='', [1]='予算 / 実績', [2]='発生日', [3]='支払日', [4]='入出金(円)', [5]='項目', [6]='楽天銀行/Amex', [7]='支払い済', [8]='支出内容'

    records=[]
    skipped=[]
    for i,row in enumerate(rows[1:], start=2):
        if len(row)<9: continue
        status=row[1].strip()
        if status not in ('実績',''):
            skipped.append((i,'予算行スキップ',row[5]))
            continue

        item=row[5].strip()
        content=row[8].strip()
        amount_raw=row[4].strip()
        pay_method=row[6].strip()
        # 発生日を年月として使用（入出金の帰属月）
        date_raw=row[2].strip() if row[2].strip() else row[3].strip()

        if not date_raw or not amount_raw or not item:
            skipped.append((i,'データ不足',item))
            continue

        ym,date_str=parse_date(date_raw)
        if not ym:
            skipped.append((i,'日付パース失敗',date_raw))
            continue

        amount=parse_yen(amount_raw)
        if amount is None or amount==0:
            skipped.append((i,'金額ゼロ/不明',amount_raw))
            continue

        code,fa_grp=map_code(item,content)
        if code is None:
            skipped.append((i,'科目コード未定義',item))
            continue

        # M-001/M-002はPL対象外なので移行スキップ
        if code in ('M-001','M-002'):
            skipped.append((i,'PL対象外スキップ',item))
            continue

        r_sheet=len(records)+2  # 仮行番号（後で再割り当て）
        records.append({
            'ym':ym,'date':date_str,'code':code,'content':content,
            'amount':amount,'method':pay_method,'fa_grp':fa_grp,
            'note':f"【Raw移行】{item}",
            'r':r_sheet,
        })

    # ソート: 年月→科目コード
    records.sort(key=lambda x:(x['ym'],x['code']))

    # 行番号再割り当て＆シート書き込み用データ生成
    data=[]
    for i,rec in enumerate(records):
        r=i+2  # P2の2行目から
        data.append([
            rec['ym'],   # A: 年月
            rec['date'], # B: 日付
            rec['code'], # C: 科目コード
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,2,FALSE)),\"\")",  # D
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,3,FALSE)),\"\")",  # E
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,4,FALSE)),\"\")",  # F
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,6,FALSE)),\"\")",  # G
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,7,FALSE)),\"\")",  # H
            f"=IFERROR(IF(C{r}=\"\",\"\",VLOOKUP(C{r},{M1}!$B:$K,8,FALSE)),\"\")",  # I
            rec['content'],  # J: 支出内容
            rec['amount'],   # K: 支払金額
            rec['method'],   # L: 支払方法
            rec['fa_grp'],   # M: 財務会計照合グループ
            rec['note'],     # N: 備考
        ])

    print(f"移行レコード数: {len(data)}")
    print(f"スキップ: {len(skipped)}件")
    for s in skipped:
        print(f"  行{s[0]}: {s[1]} / {s[2]}")

    if data:
        end_row=len(data)+1
        p2.update(range_name=f"A2:N{end_row}",values=data,value_input_option="USER_ENTERED")

    # 科目別集計
    from collections import Counter
    code_cnt=Counter(r['code'] for r in records)
    print("\n=== 科目別件数 ===")
    for c,n in sorted(code_cnt.items()):
        print(f"  {c}: {n}件")

    print(f"\n✅ [P2]PL(入出金) に {len(data)}行書き込み完了")

if __name__=="__main__":
    main()
