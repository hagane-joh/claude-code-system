"""[R3]売上原価検算 / [M4]照合マッピング / [M3]正常化EBITDA の作成"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID = '1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

HEADER_BG  = {"red":0.122,"green":0.161,"blue":0.216}
WHITE      = {"red":1.0,  "green":1.0,  "blue":1.0}
FORMULA_BG = {"red":0.949,"green":0.969,"blue":0.992}
GREEN_LT   = {"red":0.851,"green":0.965,"blue":0.851}
YELLOW_LT  = {"red":1.0,  "green":0.976,"blue":0.820}
RED_LT     = {"red":1.0,  "green":0.800,"blue":0.800}
GRAY_LT    = {"red":0.941,"green":0.941,"blue":0.941}
NAVY       = {"red":0.102,"green":0.227,"blue":0.361}
TEAL_LT    = {"red":0.878,"green":0.957,"blue":0.949}

def rgb(c): return {k:c[k] for k in ("red","green","blue")}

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

def col_width_reqs(sid, widths):
    return [{"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"COLUMNS",
             "startIndex":i,"endIndex":i+1},"properties":{"pixelSize":w},"fields":"pixelSize"}}
            for i,w in enumerate(widths)]

def currency_req(sid, sc, ec, nr):
    return {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":nr,
            "startColumnIndex":sc,"endColumnIndex":ec},
            "cell":{"userEnteredFormat":{"numberFormat":{"type":"CURRENCY","pattern":"¥#,##0"}}},
            "fields":"userEnteredFormat.numberFormat"}}

def bg_req(sid, sr, er, sc, ec, color):
    return {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":sr,"endRowIndex":er,
            "startColumnIndex":sc,"endColumnIndex":ec},
            "cell":{"userEnteredFormat":{"backgroundColor":rgb(color)}},
            "fields":"userEnteredFormat.backgroundColor"}}

# ─────────────────────────────────────────────
# [R3] 売上原価検算
# ─────────────────────────────────────────────
def create_r3(ss):
    name = '[R3]売上原価検算'
    MONTHS = ["2025-10","2025-11","2025-12","2026-01","2026-02","2026-03",
              "2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]
    HEADER = ["年月","期首棚卸高\n(D-001)","期首前払金\n(D-005)",
              "当期製造費(本生産)\n(C-001/P2)",
              "期末前払金\n(D-004)","期末棚卸高\n(D-002)",
              "管理会計計算\n売上原価(G)","B/S由来\n売上原価(手入力)",
              "差額\n(G-H)","差額率","ステータス","備考"]
    P1 = "'[P1]PL(発生)'"
    P2 = "'[P2]PL(入出金)'"

    existing = [ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws = ss.add_worksheet(title=name, rows=20, cols=12)
    sid = ws.id

    ws.update(range_name="A1:L1", values=[HEADER])

    rows = []
    for i, m in enumerate(MONTHS):
        r = i + 2
        b = f'=IFERROR(SUMIFS({P1}!$L:$L,{P1}!$A:$A,A{r},{P1}!$C:$C,"D-001"),0)'
        c = f'=IFERROR(SUMIFS({P1}!$L:$L,{P1}!$A:$A,A{r},{P1}!$C:$C,"D-005"),0)'
        d = f'=IFERROR(SUMIFS({P2}!$K:$K,{P2}!$A:$A,A{r},{P2}!$C:$C,"C-001"),0)'
        e = f'=IFERROR(SUMIFS({P1}!$L:$L,{P1}!$A:$A,A{r},{P1}!$C:$C,"D-004"),0)'
        f_ = f'=IFERROR(SUMIFS({P1}!$L:$L,{P1}!$A:$A,A{r},{P1}!$C:$C,"D-002"),0)'
        g = f'=B{r}+C{r}+D{r}-E{r}-F{r}'
        diff = f'=IF(H{r}="","",G{r}-H{r})'
        rate = f'=IFERROR(IF(H{r}=0,"",I{r}/H{r}),"")'
        status = (f'=IF(H{r}="","",IF(ABS(J{r})<=0.05,"✅ 整合",'
                  f'IF(ABS(J{r})<=0.10,"⚠️ 要確認","🔴 乖離調査")))')
        rows.append([m, b, c, d, e, f_, g, "", diff, rate, status, ""])

    ws.update(range_name=f"A2:L{len(rows)+1}", values=rows, value_input_option="USER_ENTERED")

    NR = len(rows) + 1
    reqs = [
        header_req(sid, 12),
        currency_req(sid, 1, 9, NR),
        bg_req(sid, 1, NR, 6, 7, FORMULA_BG),   # G: 自動計算
        bg_req(sid, 1, NR, 8, 9, FORMULA_BG),   # I: 差額
        {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":NR,
            "startColumnIndex":9,"endColumnIndex":10},
            "cell":{"userEnteredFormat":{"numberFormat":{"type":"PERCENT","pattern":"0.0%"}}},
            "fields":"userEnteredFormat.numberFormat"}},
        freeze_req(sid, 1, 1),
        # ステータス別色
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":NR,"startColumnIndex":0,"endColumnIndex":12}],
            "booleanRule":{"condition":{"type":"CUSTOM_FORMULA",
            "values":[{"userEnteredValue":'=$K2="✅ 整合"'}]},
            "format":{"backgroundColor":rgb(GREEN_LT)}}},"index":0}},
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":NR,"startColumnIndex":0,"endColumnIndex":12}],
            "booleanRule":{"condition":{"type":"CUSTOM_FORMULA",
            "values":[{"userEnteredValue":'=$K2="🔴 乖離調査"'}]},
            "format":{"backgroundColor":rgb(RED_LT)}}},"index":1}},
    ] + col_width_reqs(sid, [90,110,110,130,110,110,120,120,90,80,110,180])
    ss.batch_update({"requests":reqs})
    print(f"✅ {name} (gid={sid})")

# ─────────────────────────────────────────────
# [M4] 照合マッピング
# ─────────────────────────────────────────────
def create_m4(ss):
    name = '[M4]照合マッピング'
    HEADER = ["財務会計科目","管理会計科目コード","管理会計科目名","照合パターン","照合ロジック","月次チェック","備考"]
    DATA = [
        # 売上
        ["純売上高","A-004,A-006,A-008~A-011","国内EC+越境EC+POPUP+卸+その他売上の合計","多→1","管理会計売上合計=財務会計純売上高","必須",""],
        ["売上値引戻り高","A-002,A-003","ディスカウント+返品","多→1","合計一致","通常","控除項目"],
        # 売上原価
        ["商品仕入高","C-001","製造費(本生産)","1→1","金額一致","通常","入出金PL用"],
        ["発送配達費","F-001〜F-004","フルフィルメント費合計","多→1","合計一致。財務会計は売上原価内","必須","管理会計では販管費扱い"],
        ["期首棚卸高","D-001","期首棚卸高","1→1","金額一致","通常",""],
        ["期末棚卸高","D-002","期末棚卸高","1→1","金額一致","通常",""],
        # 広告宣伝費
        ["広告宣伝費","E1-001〜E1-003","広告費/Meta国内+Google国内+Meta海外","多→1","E-1広告費合計=財務会計広告宣伝費","必須",""],
        ["事業成長支援費","E2-001〜E2-009","変幻支援費(全行合計)","多→1","管理会計変幻支援費全行合計=財務会計事業成長支援費","必須","完全一致必須"],
        ["撮影費","E3-001","販促費/撮影費","1→1","金額一致","通常",""],
        ["サンプル仕入","E3-003,H-001","R&D費/サンプル製造費+販促費/サンプルその他","多→1","合計一致","通常",""],
        ["寄付金","E3-004","販促費/寄付金・スポンサー","1→1","金額一致","通常",""],
        # 支払手数料・システム
        ["支払手数料","G2-001〜G2-004","支払手数料合計","多→1","管理会計支払手数料合計=財務会計支払手数料","必須",""],
        ["管理諸費","G-001〜G-003,E3-002,I-015他","システム費+販促費(一部)+管理費(一部)","多→1","Amex明細から分解入力→合計照合","注意","Amex経費の集約科目。¥8,011,064/年"],
        # 管理費1:1
        ["役員報酬","I-001","管理費/役員報酬(比企)","1→1","金額一致","通常","正常化調整ゼロ"],
        ["法定福利費","I-002","管理費/法定福利費","1→1","金額一致","通常",""],
        ["厚生費","I-003","管理費/厚生費","1→1","金額一致","通常",""],
        ["旅費交通費","I-004","管理費/旅費交通費","1→1","金額一致","通常","オーナー経費候補"],
        ["通信交通費","I-004,I-005","管理費/通信費+旅費交通費","多→1","合計一致","通常",""],
        ["地代家賃","I-006","管理費/地代家賃","1→1","金額一致","通常","月次変動あり"],
        ["賃借料","I-007","管理費/賃借料","1→1","金額一致","通常",""],
        ["修繕費","I-008","管理費/修繕費","1→1","金額一致","通常",""],
        ["事務用消耗品費","I-009","管理費/消耗品費(事務用)","1→1","金額一致","通常",""],
        ["消耗品費","I-010","管理費/消耗品費(一般)","1→1","金額一致","通常",""],
        ["接待交際費","I-011","管理費/接待交際費","1→1","金額一致","通常","オーナー経費候補"],
        ["保険料","I-012","管理費/保険料","1→1","金額一致","通常",""],
        ["租税公課","I-013","管理費/租税公課","1→1","金額一致","通常","中間納税等含む"],
        ["雑費","I-014","管理費/雑費","1→1","金額一致","通常","オーナー経費候補"],
        ["減価償却費","I-016","管理費/減価償却費","1→1","金額一致","通常","¥677,096/年。EBITDA加算対象"],
        ["貸倒償却","I-017","管理費/貸倒償却","1→1","金額一致","通常",""],
        # 営業外・特別損益・税金
        ["受取利息","J-001","受取利息","1→1","金額一致","通常",""],
        ["支払利息","J-002","支払利息","1→1","金額一致","通常","現状ゼロ"],
        ["雑収入","J-003","雑収入(営業外)","1→1","金額一致","通常",""],
        ["固定資産売却収入","K-001","固定資産売却益","1→1","金額一致","通常",""],
        ["法人税、住民税及び事業税","L-001","法人税・住民税・事業税","1→1","金額一致","通常",""],
        ["法人税等調整額","L-002","法人税等調整額","1→1","金額一致","通常",""],
    ]

    existing = [ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws = ss.add_worksheet(title=name, rows=len(DATA)+5, cols=7)
    sid = ws.id

    ws.update(range_name="A1:G1", values=[HEADER])
    ws.update(range_name=f"A2:G{len(DATA)+1}", values=DATA)

    NR = len(DATA) + 1
    reqs = [
        header_req(sid, 7),
        freeze_req(sid, 1, 1),
        {"setBasicFilter":{"filter":{"range":{"sheetId":sid,"startRowIndex":0,
            "endRowIndex":NR,"startColumnIndex":0,"endColumnIndex":7}}}},
        # 必須行: 黄色
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":NR,"startColumnIndex":0,"endColumnIndex":7}],
            "booleanRule":{"condition":{"type":"TEXT_EQ",
            "values":[{"userEnteredValue":"必須"}]},
            "format":{"backgroundColor":rgb(YELLOW_LT)}}},"index":0}},
        # 注意行: 薄青
        {"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,"startRowIndex":1,
            "endRowIndex":NR,"startColumnIndex":0,"endColumnIndex":7}],
            "booleanRule":{"condition":{"type":"CUSTOM_FORMULA",
            "values":[{"userEnteredValue":'=$F2="注意"'}]},
            "format":{"backgroundColor":rgb(TEAL_LT)}}},"index":1}},
    ] + col_width_reqs(sid, [170,160,250,90,280,80,220])
    ss.batch_update({"requests":reqs})
    print(f"✅ {name} (gid={sid})")

# ─────────────────────────────────────────────
# [M3] 正常化EBITDA
# ─────────────────────────────────────────────
def create_m3(ss):
    name = '[M3]正常化EBITDA'
    MONTHS = ["2025-10","2025-11","2025-12","2026-01","2026-02","2026-03",
              "2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]
    P1 = "'[P1]PL(発生)'"

    # Month cols D(3)~O(14), Year P(15)
    def cl(n): # col letter from 0-index
        n+=1; s=""
        while n>0: s=chr(64+(n-1)%26+1)+s; n=(n-1)//26
        return s
    MCOLS = [cl(i) for i in range(3,15)]   # D〜O
    YC = cl(15)                             # P

    def sf_cat(c, cat):
        return f'=SUMIFS({P1}!$L:$L,{P1}!$A:$A,{c}$1,{P1}!$D:$D,"{cat}")'
    def sf_sub(c, cat, sub):
        return f'=SUMIFS({P1}!$L:$L,{P1}!$A:$A,{c}$1,{P1}!$D:$D,"{cat}",{P1}!$E:$E,"{sub}")'
    def sf_code(c, code):
        return f'=SUMIFS({P1}!$L:$L,{P1}!$A:$A,{c}$1,{P1}!$C:$C,"{code}")'
    def yr(c, r):   # year total: SUM across months
        return f'=SUM(D{r}:O{r})'
    def pct(c, num_r, den_r):
        return f'=IFERROR(IF({c}{den_r}=0,"",{c}{num_r}/{c}{den_r}),"")'

    # Row definitions: (label, code_ref, logic, fn_type, fn_args)
    # fn_type: SF_CAT, SF_SUB, SF_CODE, CALC, PCT, SUM_R, MANUAL, SEP
    ROWS = [
        # row 2
        ("売上高合計",              "A-004,A-006,A-008~A-011", "発生主義売上合計",        "SF_CAT",  ("売上",)),
        # row 3
        ("売上原価合計",            "B-001〜B-008",            "売上原価合計",             "SF_CAT",  ("売上原価",)),
        # row 4
        ("売上総利益",              "",                         "=売上高-売上原価",         "CALC",    ("c2-c3",)),
        # row 5
        ("売上総利益率",            "",                         "=売上総利益/売上高",       "PCT",     (4, 2)),
        # row 6 (separator)
        ("",                        "",                         "",                         "SEP",     ()),
        # row 7
        ("広告費(E-1)",             "E1-001〜E1-003",          "広告費(媒体費)合計",       "SF_SUB",  ("広告宣伝費","広告費(媒体費)")),
        # row 8
        ("変幻支援費(E-2)",         "E2-001〜E2-009",          "事業成長支援費≡変幻支援費","SF_SUB",  ("広告宣伝費","変幻支援費")),
        # row 9
        ("販促費(E-3)",             "E3-001〜E3-005",          "販促費合計",               "SF_SUB",  ("広告宣伝費","販促費")),
        # row 10
        ("フルフィルメント費(F)",   "F-001〜F-004",            "発送配達費≡フルフィルメント費","SF_CAT",("フルフィルメント費",)),
        # row 11
        ("システム費(G)",           "G-001〜G-003",            "システム費合計",            "SF_CAT",  ("システム費",)),
        # row 12
        ("支払手数料(G-2)",         "G2-001〜G2-004",          "支払手数料合計",            "SF_CAT",  ("支払手数料",)),
        # row 13
        ("R&D費(H)",                "H-001",                   "R&D費合計",                "SF_CAT",  ("R&D費",)),
        # row 14
        ("管理費(I)",               "I-001〜I-017",            "管理費合計",               "SF_CAT",  ("管理費",)),
        # row 15
        ("販管費合計",              "",                         "=SUM(広告費〜管理費)",     "SUM_R",   (7,14)),
        # row 16 (separator)
        ("",                        "",                         "",                         "SEP",     ()),
        # row 17
        ("EBIT(営業利益)",          "",                         "=売上総利益-販管費合計",   "CALC",    ("c4-c15",)),
        # row 18
        ("+減価償却費",             "I-016",                   "¥677,096/年。EBITDA加算",  "SF_CODE", ("I-016",)),
        # row 19
        ("EBITDA",                  "",                         "=EBIT+減価償却費",         "CALC",    ("c17+c18",)),
        # row 20 (separator)
        ("",                        "",                         "",                         "SEP",     ()),
        # row 21 (section header)
        ("── 正常化調整 ──",       "",                         "",                         "SEP",     ()),
        # row 22
        ("+成長支援フィー加算戻し", "E2-008",                  "¥300k×12=¥3.6M/年。確実カット","SF_CODE",("E2-008",)),
        # row 23
        ("+広告費/Meta広告(海外)",  "E1-003",                  "投資タグ",                 "SF_CODE", ("E1-003",)),
        # row 24
        ("+販促費/撮影費",          "E3-001",                  "投資タグ",                 "SF_CODE", ("E3-001",)),
        # row 25
        ("+変幻支援費/ショールーム","E2-006",                  "投資タグ。カット候補",      "SF_CODE", ("E2-006",)),
        # row 26
        ("+変幻支援費/WWD掲載料",   "E2-004",                  "投資タグ。カット候補",      "SF_CODE", ("E2-004",)),
        # row 27
        ("+M&A関連費用",            "K-004",                   "一過性",                   "SF_CODE", ("K-004",)),
        # row 28
        ("±変幻支援費フィー分",    "E2-001他",                 "委託額-代替コスト。手動",  "MANUAL",  ()),
        # row 29
        ("正常化調整合計",          "",                         "=SUM(22〜28)",             "SUM_R",   (22,28)),
        # row 30
        ("正常化EBITDA",            "",                         "=EBITDA+正常化調整合計",   "CALC",    ("c19+c29",)),
        # row 31
        ("正常化EBITDA率",          "",                         "=正常化EBITDA/売上高",     "PCT",     (30, 2)),
    ]

    def get_f(fn_type, args, c, r, is_year):
        if is_year and fn_type in ("SF_CAT","SF_SUB","SF_CODE"):
            return f"=SUM(D{r}:O{r})"
        if fn_type == "SF_CAT":  return sf_cat(c, args[0])
        if fn_type == "SF_SUB":  return sf_sub(c, args[0], args[1])
        if fn_type == "SF_CODE": return sf_code(c, args[0])
        if fn_type == "SUM_R":
            s,e = args; return f"=SUM({c}{s}:{c}{e})"
        if fn_type == "CALC":
            expr = args[0].replace("c", c); return f"={expr}"
        if fn_type == "PCT":
            nr, dr = args; return pct(c, nr, dr)
        return ""

    # Header row
    header = ["項目","科目コード","計算ロジック"] + MONTHS + ["R7期合計"]

    # Build all rows
    all_data = [header]
    for r_idx, (label, code, logic, fn_type, args) in enumerate(ROWS):
        r = r_idx + 2  # sheet row number
        row_data = [label, code, logic]
        for mc in MCOLS:
            row_data.append(get_f(fn_type, args, mc, r, False))
        row_data.append(get_f(fn_type, args, YC, r, True))
        all_data.append(row_data)

    existing = [ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws = ss.add_worksheet(title=name, rows=40, cols=16)
    sid = ws.id

    ws.update(range_name="A1:P32", values=all_data, value_input_option="USER_ENTERED")

    NR = len(ROWS) + 1
    reqs = [
        # ヘッダー行
        header_req(sid, 16),
        # A列ヘッダー: 太字固定
        freeze_req(sid, 1, 3),
        # 月次列(D〜O)と年計列(P): 通貨フォーマット(数値行のみ)
        currency_req(sid, 3, 16, NR),
        # PCT行(5,31): %フォーマット
        {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":4,"endRowIndex":5,
            "startColumnIndex":3,"endColumnIndex":16},
            "cell":{"userEnteredFormat":{"numberFormat":{"type":"PERCENT","pattern":"0.0%"}}},
            "fields":"userEnteredFormat.numberFormat"}},
        {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":30,"endRowIndex":31,
            "startColumnIndex":3,"endColumnIndex":16},
            "cell":{"userEnteredFormat":{"numberFormat":{"type":"PERCENT","pattern":"0.0%"}}},
            "fields":"userEnteredFormat.numberFormat"}},
        # 年計列(P)を薄グレー
        bg_req(sid, 1, NR, 15, 16, GRAY_LT),
        # EBITDA行(19)を強調: 薄青
        bg_req(sid, 18, 19, 0, 16, TEAL_LT),
        # 正常化EBITDA行(30)を強調: 黄色
        bg_req(sid, 29, 30, 0, 16, YELLOW_LT),
        # 正常化調整セクション行(21)をネイビー
        {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":20,"endRowIndex":21,
            "startColumnIndex":0,"endColumnIndex":16},
            "cell":{"userEnteredFormat":{"backgroundColor":rgb(NAVY),
            "textFormat":{"foregroundColor":rgb(WHITE),"bold":True}}},
            "fields":"userEnteredFormat(backgroundColor,textFormat)"}},
        # 自動計算列(A-C)以外の数式セル: フォーミュラ列を薄青
        bg_req(sid, 1, NR, 3, 15, FORMULA_BG),
        # 手動入力行(28): 白に戻す
        bg_req(sid, 27, 28, 3, 16, WHITE),
    ] + col_width_reqs(sid, [200,130,170]+[85]*12+[100])
    ss.batch_update({"requests":reqs})
    print(f"✅ {name} (gid={sid})")

# ─────────────────────────────────────────────
def main():
    creds = Credentials.from_service_account_file("credentials/service-account.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SPREADSHEET_ID)
    create_r3(ss)
    create_m4(ss)
    create_m3(ss)
    print("全シート完了")

if __name__ == "__main__":
    main()
