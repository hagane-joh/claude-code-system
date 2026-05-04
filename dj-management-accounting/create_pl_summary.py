"""[P1]PL(発生)の詳細取引データを集計して、従来のPL形式（項目×月）に変換"""
import gspread
from google.oauth2.service_account import Credentials
from collections import defaultdict
from datetime import datetime

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

# PL行の階層構造定義
PL_STRUCTURE={
    '売上': {
        'label': '売上',
        'codes': ['A-004', 'A-006', 'A-008', 'A-009', 'A-010', 'A-011'],  # ネット売上群
        'type': 'sum'
    },
    '売上原価': {
        'label': '売上原価',
        'codes': ['B-001', 'B-002', 'B-003', 'B-004', 'B-005', 'B-006', 'B-007', 'B-008'],
        'type': 'sum'
    },
    '売上総利益': {
        'label': '売上総利益',
        'formula': '=B{r}-C{r}',  # 売上-売上原価
        'type': 'calc'
    },
    '販売管理費': {
        'label': '販売管理費',
        'codes': ['E1-001','E1-002','E1-003','E2-001','E2-002','E2-003','E2-004','E2-005','E2-006','E2-007','E2-008','E2-009',
                  'E3-001','E3-002','E3-003','E3-004','E3-005',
                  'F-001','F-002','F-003','F-004','G-001','G-002','G-003','G2-001','G2-002','G2-003','G2-004'],
        'type': 'sum'
    },
    '営業利益': {
        'label': '営業利益',
        'formula': '=D{r}-E{r}',  # 売上総利益-販管費
        'type': 'calc'
    },
    '営業外損益': {
        'label': '営業外損益',
        'codes': ['J-001','J-002','J-003','J-004'],
        'type': 'sum'
    },
    '特別損益': {
        'label': '特別損益',
        'codes': ['K-001','K-002','K-003','K-004','K-005'],
        'type': 'sum'
    },
    '税金等': {
        'label': '税金等',
        'codes': ['L-001','L-002'],
        'type': 'sum'
    },
    '当期利益': {
        'label': '当期利益',
        'formula': '=F{r}+G{r}+H{r}-I{r}',  # 営業利益+営業外+特別-税金
        'type': 'calc'
    },
}

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    # [P1]データを読み込み
    print("Reading [P1]PL(発生)...")
    p1=ss.worksheet('[P1]PL(発生)')
    p1_rows=p1.get("A1:M620")

    # 年月ごと・科目コードごとに金額を集計
    data_by_month_code=defaultdict(lambda: defaultdict(float))
    months_set=set()

    for i,row in enumerate(p1_rows[1:]):  # ヘッダースキップ
        if len(row)<12: continue

        ym=row[0].strip() if len(row)>0 else ''  # A列：年月
        if not ym: continue

        code=row[2].strip() if len(row)>2 else ''  # C列：科目コード
        if not code: continue

        # L列の実績額を取得
        try:
            amt_str=str(row[11]).replace(',','').replace('¥','').strip()
            if not amt_str: continue
            amt=float(amt_str)
        except:
            continue

        data_by_month_code[ym][code]+=amt
        months_set.add(ym)

    # 月をソート
    months=sorted(list(months_set))
    print(f"取得月数: {len(months)}")
    print(f"月: {months[:3]}...{months[-3:]}")

    # ヘルパー関数
    def col_letter(n):
        result=''
        while n>=0:
            result=chr(65+n%26)+result
            n=n//26-1
        return result

    # 新しいシートを作成
    name='[P1]PL(発生)-集計'
    existing=[ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))

    # 十分な列数を確保
    ws=ss.add_worksheet(title=name, rows=50, cols=max(50, len(months)+2))
    sid=ws.id

    # ヘッダー行を作成
    header=['項目']+months
    end_col=col_letter(len(header)-1)
    ws.update(range_name=f"A1:{end_col}1", values=[header])

    # PL行を作成
    data_rows=[]

    for idx,(line_key,line_config) in enumerate(PL_STRUCTURE.items()):
        data_row=[line_config['label']]

        if line_config['type']=='sum':
            # 対象コードの合計を計算
            codes=line_config['codes']
            for month in months:
                month_total=sum(data_by_month_code[month].get(code,0) for code in codes)
                data_row.append(month_total if month_total else '')

        elif line_config['type']=='calc':
            # 計算式を使用
            formula_template=line_config['formula']
            for j,month in enumerate(months):
                col_idx=j+2  # B列以降

                # 行番号は2から始まる（ヘッダーは1）
                sheet_row=idx+2
                formula=formula_template.replace('{r}',str(sheet_row))
                data_row.append(formula)

        data_rows.append(data_row)

    # データを書き込み
    for i,row in enumerate(data_rows):
        start_row=i+2
        end_col=col_letter(len(row)-1)
        ws.update(range_name=f"A{start_row}:{end_col}{start_row}", values=[row])

    # フォーマット
    reqs=[]

    # ヘッダー行のフォーマット
    reqs.append({"repeatCell":{
        "range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,"startColumnIndex":0,"endColumnIndex":len(months)+1},
        "cell":{"userEnteredFormat":{"backgroundColor":{"red":0.2,"green":0.2,"blue":0.2},"textFormat":{"foregroundColor":{"red":1,"green":1,"blue":1},"bold":True}}},
        "fields":"userEnteredFormat(backgroundColor,textFormat)"
    }})

    # 列幅設定
    reqs.append({"updateDimensionProperties":{
        "range":{"sheetId":sid,"dimension":"COLUMNS","startIndex":0,"endIndex":1},
        "properties":{"pixelSize":150},
        "fields":"pixelSize"
    }})

    for i in range(1,len(months)+1):
        reqs.append({"updateDimensionProperties":{
            "range":{"sheetId":sid,"dimension":"COLUMNS","startIndex":i,"endIndex":i+1},
            "properties":{"pixelSize":120},
            "fields":"pixelSize"
        }})

    # 数値フォーマット（金額）
    reqs.append({"repeatCell":{
        "range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":len(data_rows)+1,"startColumnIndex":1,"endColumnIndex":len(months)+1},
        "cell":{"userEnteredFormat":{"numberFormat":{"type":"CURRENCY","pattern":"¥#,##0"}}},
        "fields":"userEnteredFormat.numberFormat"
    }})

    if reqs:
        ss.batch_update({"requests":reqs})

    print(f"✅ {name} 作成完了 (gid={sid})")
    print(f"  行数: {len(data_rows)}")
    print(f"  月数: {len(months)}")

if __name__=="__main__":
    main()
