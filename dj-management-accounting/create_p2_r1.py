"""[P2]PL(入出金) と [R1]予実照合 の作成"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID = '1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

HEADER_BG = {"red":0.122,"green":0.161,"blue":0.216}
WHITE     = {"red":1.0,"green":1.0,"blue":1.0}
FORMULA_BG= {"red":0.949,"green":0.969,"blue":0.992}
ORANGE_LT = {"red":1.0,"green":0.929,"blue":0.776}
GREEN_LT  = {"red":0.851,"green":0.965,"blue":0.851}
RED_LT    = {"red":1.0,"green":0.800,"blue":0.800}
YELLOW_LT = {"red":1.0,"green":0.976,"blue":0.820}

def rgb(c): return {"red":c["red"],"green":c["green"],"blue":c["blue"]}

def header_req(sid, n_cols):
    return {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,
            "startColumnIndex":0,"endColumnIndex":n_cols},
            "cell":{"userEnteredFormat":{"backgroundColor":rgb(HEADER_BG),
            "textFormat":{"foregroundColor":rgb(WHITE),"bold":True},
            "horizontalAlignment":"CENTER"}},
            "fields":"userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"}}

def freeze_req(sid, rows, cols):
    return {"updateSheetProperties":{"properties":{"sheetId":sid,
            "gridProperties":{"frozenRowCount":rows,"frozenColumnCount":cols}},
            "fields":"gridProperties.frozenRowCount,gridProperties.frozenColumnCount"}}

def filter_req(sid, n_rows, n_cols):
    return {"setBasicFilter":{"filter":{"range":{"sheetId":sid,"startRowIndex":0,
            "endRowIndex":n_rows,"startColumnIndex":0,"endColumnIndex":n_cols}}}}

def col_width_req(sid, col_widths):
    reqs = []
    for i,w in enumerate(col_widths):
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,
            "dimension":"COLUMNS","startIndex":i,"endIndex":i+1},
            "properties":{"pixelSize":w},"fields":"pixelSize"}})
    return reqs

def currency_req(sid, start_col, end_col, n_rows):
    return {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":n_rows,
            "startColumnIndex":start_col,"endColumnIndex":end_col},
            "cell":{"userEnteredFormat":{"numberFormat":{"type":"CURRENCY","pattern":"¥#,##0"}}},
            "fields":"userEnteredFormat.numberFormat"}}

# ---------------------------------------------------------------
def create_p2(ss):
    name = '[P2]PL(入出金)'
    DATA_ROWS = 500
    HEADER = ["年月","日付","科目コード","大分類","中分類","科目名","チャネル","タグ",
              "変幻自在フラグ","支出内容(摘要/発注番号)","支払金額","支払方法","財務会計照合グループ","備考"]
    M1 = "'[M1]科目マスタ'"

    existing = [ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws = ss.add_worksheet(title=name, rows=DATA_ROWS+2, cols=14)
    sid = ws.id

    ws.update(range_name="A1:N1", values=[HEADER])

    rows = []
    for i in range(2, DATA_ROWS+2):
        rows.append([
            "", "",  # A, B 手入力
            "",      # C ドロップダウン
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,2,FALSE)),\"\")",  # D
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,3,FALSE)),\"\")",  # E
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,4,FALSE)),\"\")",  # F
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,6,FALSE)),\"\")",  # G
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,7,FALSE)),\"\")",  # H
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},{M1}!$B:$K,8,FALSE)),\"\")",  # I
            "", "", "", "", "",  # J,K,L,M,N 手入力
        ])
    ws.update(range_name=f"A2:N{DATA_ROWS+1}", values=rows, value_input_option="USER_ENTERED")

    reqs = [
        header_req(sid, 14),
        {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":DATA_ROWS+1,
            "startColumnIndex":3,"endColumnIndex":9},
            "cell":{"userEnteredFormat":{"backgroundColor":rgb(FORMULA_BG)}},
            "fields":"userEnteredFormat.backgroundColor"}},
        currency_req(sid, 10, 11, DATA_ROWS+1),
        freeze_req(sid, 1, 3),
        filter_req(sid, DATA_ROWS+1, 14),
        {"setDataValidation":{"range":{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":DATA_ROWS+1,"startColumnIndex":2,"endColumnIndex":3},
            "rule":{"condition":{"type":"ONE_OF_RANGE",
            "values":[{"userEnteredValue":"='[M1]科目マスタ'!$B$2:$B$86"}]},
            "showCustomUi":True,"strict":False}}},
        {"setDataValidation":{"range":{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":DATA_ROWS+1,"startColumnIndex":11,"endColumnIndex":12},
            "rule":{"condition":{"type":"ONE_OF_LIST",
            "values":[{"userEnteredValue":"Amex"},{"userEnteredValue":"楽天銀行"},
                      {"userEnteredValue":"銀行振込"},{"userEnteredValue":"その他"}]},
            "showCustomUi":True,"strict":False}}},
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":DATA_ROWS+1,"startColumnIndex":0,"endColumnIndex":14}],
            "booleanRule":{"condition":{"type":"CUSTOM_FORMULA",
            "values":[{"userEnteredValue":"=$I2=\"TRUE\""}]},
            "format":{"backgroundColor":rgb(ORANGE_LT)}}},"index":0}},
    ] + col_width_req(sid, [90,110,100,100,110,240,70,80,110,230,100,100,140,160])
    ss.batch_update({"requests":reqs})
    print(f"✅ {name} (gid={sid})")
    return sid

# ---------------------------------------------------------------
def create_r1(ss):
    name = '[R1]予実照合'
    MONTHS = ["2025-10","2025-11","2025-12","2026-01","2026-02","2026-03",
              "2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]
    GROUPS = [
        ("売上照合",         "純売上高",         10000, "必須"),
        ("変幻支援費照合",   "事業成長支援費",   10000, "必須"),
        ("支払手数料照合",   "支払手数料",       10000, "必須"),
        ("広告宣伝費照合",   "広告宣伝費",       10000, "通常"),
        ("フルフィルメント費照合","発送配達費",  10000, "通常"),
        ("管理諸費照合",     "管理諸費",         10000, "注意"),
        ("役員報酬照合",     "役員報酬",             0, "通常"),
        ("減価償却費照合",   "減価償却費",           0, "通常"),
    ]
    HEADER = ["年月","照合グループ","財務会計科目","財務会計金額(手入力)",
              "管理会計SUMIF集計","差額","許容差","ステータス","照合区分","備考"]
    P1 = "'[P1]PL(発生)'"

    existing = [ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws = ss.add_worksheet(title=name, rows=200, cols=10)
    sid = ws.id

    ws.update(range_name="A1:J1", values=[HEADER])

    data = []
    for m in MONTHS:
        for grp, fa_acct, tol, cls in GROUPS:
            r = len(data) + 2  # row number in sheet (1-indexed, header=1)
            sumifs = f'=IFERROR(SUMIFS({P1}!$L:$L,{P1}!$A:$A,A{r},{P1}!$N:$N,C{r}),0)'
            diff   = f'=IF(D{r}="","",E{r}-D{r})'
            status = (f'=IF(D{r}="","",IF(ABS(F{r})<={tol},"✅ 許容差内",'
                      f'IF(ABS(F{r})<=50000,"⚠️ 要確認","🔴 乖離調査")))')
            data.append([m, grp, fa_acct, "", sumifs, diff, tol, status, cls, ""])
    ws.update(range_name=f"A2:J{len(data)+1}", values=data, value_input_option="USER_ENTERED")

    TOTAL_ROWS = len(data) + 1
    reqs = [
        header_req(sid, 10),
        currency_req(sid, 3, 6, TOTAL_ROWS),
        currency_req(sid, 6, 7, TOTAL_ROWS),
        freeze_req(sid, 1, 3),
        filter_req(sid, TOTAL_ROWS, 10),
        # 必須行をオレンジ
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":TOTAL_ROWS,"startColumnIndex":0,"endColumnIndex":10}],
            "booleanRule":{"condition":{"type":"CUSTOM_FORMULA",
            "values":[{"userEnteredValue":'=$I2="必須"'}]},
            "format":{"backgroundColor":rgb(YELLOW_LT)}}},"index":0}},
        # 差額マイナス（管理会計が財務より少ない）を赤
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":TOTAL_ROWS,"startColumnIndex":5,"endColumnIndex":6}],
            "booleanRule":{"condition":{"type":"NUMBER_NOT_BETWEEN",
            "values":[{"userEnteredValue":"-10000"},{"userEnteredValue":"10000"}]},
            "format":{"backgroundColor":rgb(RED_LT)}}},"index":1}},
    ] + col_width_req(sid, [90,140,130,150,150,100,80,130,80,200])
    ss.batch_update({"requests":reqs})
    print(f"✅ {name} (gid={sid})")
    return sid

# ---------------------------------------------------------------
def main():
    creds = Credentials.from_service_account_file("credentials/service-account.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SPREADSHEET_ID)
    create_p2(ss)
    create_r1(ss)
    print("完了")

if __name__ == "__main__":
    main()
