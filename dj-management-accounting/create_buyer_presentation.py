"""Phase 2 Step 2-3: [B1]買い手提示フォーマット シート作成"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

NAV    ={"red":0.122,"green":0.161,"blue":0.216}
WHITE  ={"red":1.0,  "green":1.0,  "blue":1.0}
TEAL   ={"red":0.184,"green":0.502,"blue":0.502}
GREEN  ={"red":0.851,"green":0.965,"blue":0.851}
YELLOW ={"red":1.0,  "green":0.976,"blue":0.820}
ORANGE ={"red":1.0,  "green":0.929,"blue":0.776}
GRAY   ={"red":0.937,"green":0.937,"blue":0.937}
RED_LT ={"red":1.0,  "green":0.850,"blue":0.850}
BLUE_LT={"red":0.878,"green":0.929,"blue":0.992}
NAVY_LT={"red":0.816,"green":0.843,"blue":0.890}

def rgb(c): return {"red":c["red"],"green":c["green"],"blue":c["blue"]}

P1="'[P1]PL(発生)'"

# R5/R6/R7期の月リスト
R5_MONTHS=["2023-10","2023-11","2023-12","2024-01","2024-02","2024-03",
           "2024-04","2024-05","2024-06","2024-07","2024-08","2024-09"]
R6_MONTHS=["2024-10","2024-11","2024-12","2025-01","2025-02","2025-03",
           "2025-04","2025-05","2025-06","2025-07","2025-08","2025-09"]
R7_MONTHS=["2025-10","2025-11","2025-12","2026-01","2026-02","2026-03",
           "2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]

def sumifs_period(months, col, cond_col, cond_val):
    """複数月のSUMIFSを+でつなぐ"""
    parts=[]
    for m in months:
        parts.append(f'SUMIFS({P1}!${col}:${col},{P1}!$A:$A,"{m}",{P1}!${cond_col}:${cond_col},"{cond_val}")')
    return "=IFERROR("+"+".join(parts)+",0)"

def sumifs_code_period(months, code):
    parts=[]
    for m in months:
        parts.append(f'SUMIFS({P1}!$L:$L,{P1}!$A:$A,"{m}",{P1}!$C:$C,"{code}")')
    return "=IFERROR("+"+".join(parts)+",0)"

def sumifs_cat_period(months, cat):
    return sumifs_period(months,"L","D",cat)

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    name='[B1]買い手提示'
    existing=[ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws=ss.add_worksheet(title=name,rows=80,cols=8)
    sid=ws.id

    # ====== シート構成 ======
    # 行1: タイトル
    # 行2: 免責注記
    # 行3: 空白
    # 行4: ヘッダー行（項目, R5期, R6期, R7期実績*, R7期換算*, 備考）
    # 行5〜: データ

    HEADER_ROW=4
    # 列定義: A=項目, B=セクション, C=R5期(2023-10〜2024-09), D=R6期(2024-10〜2025-09), E=R7期実績(入力済月), F=R7期換算年率, G=正常化後, H=備考

    # ----- ヘッダー行 -----
    title=[["DAUGHTERS JEWELRY 管理会計PL — 正常化EBITDA サマリー","","","","","","",""]]
    note=[["※ 本資料はM&A検討用の管理会計ベース試算です。財務会計との照合は[R1]予実照合シートを参照ください。","","","","","","",""]]
    blank=[[""]*8]
    headers=[["項目","",f"R5期\n2023/10〜2024/09",f"R6期\n2024/10〜2025/09",
              f"R7期(実績)\n2025/10〜入力済月","R7期(年率換算)\n×12/入力月数",
              "R7期(正常化後)\n年率換算ベース","備考・注意事項"]]

    # ----- データ行定義 -----
    # 各行: (セクション, 項目名, R5式, R6式, R7実績式, R7換算式, 備考)
    # R7実績月数: 7ヶ月（10月〜4月）→ 換算係数 12/7
    R7_MONTHS_ENTERED=7  # 2025-10〜2026-04
    R7_CONV=f"12/{R7_MONTHS_ENTERED}"  # 換算係数

    def r5(formula_fn): return formula_fn(R5_MONTHS)
    def r6(formula_fn): return formula_fn(R6_MONTHS)
    def r7(formula_fn): return formula_fn(R7_MONTHS[:R7_MONTHS_ENTERED])

    def row(section, label, r5_fn, r6_fn, r7_fn, note="", is_pct=False, highlight=None):
        r5_val=r5_fn() if r5_fn else ""
        r6_val=r6_fn() if r6_fn else ""
        r7_val=r7_fn() if r7_fn else ""
        return {
            "section":section,"label":label,
            "r5":r5_val,"r6":r6_val,"r7":r7_val,
            "conv":f"=IF(E{{r}}<>\"\",E{{r}}*{R7_CONV},\"\")" if r7_fn and not is_pct else "",
            "norm":"","note":note,"is_pct":is_pct,"highlight":highlight
        }

    ROWS=[
        row("売上","売上高合計",
            lambda: sumifs_cat_period(R5_MONTHS,"売上"),
            lambda: sumifs_cat_period(R6_MONTHS,"売上"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"売上"),
            "A-004+A-006+A-008〜A-011"),
        row("売上","売上原価合計",
            lambda: sumifs_cat_period(R5_MONTHS,"売上原価"),
            lambda: sumifs_cat_period(R6_MONTHS,"売上原価"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"売上原価"),
            "B-001〜B-008。Matrixify積上げ"),
        {"section":"売上","label":"売上総利益","r5":"=C5-C6","r6":"=D5-D6","r7":"=E5-E6",
         "conv":f"=IF(E7<>\"\",E7*{R7_CONV},\"\")","norm":"","note":"","is_pct":False,"highlight":"gross"},
        {"section":"売上","label":"売上総利益率","r5":"=IFERROR(C7/C5,\"\")","r6":"=IFERROR(D7/D5,\"\")","r7":"=IFERROR(E7/E5,\"\")","conv":"","norm":"","note":"","is_pct":True,"highlight":None},
        {"section":"sep","label":"","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":None},
        row("販管費","広告費(E-1)",
            lambda: sumifs_cat_period(R5_MONTHS,"広告宣伝費"),
            lambda: sumifs_cat_period(R6_MONTHS,"広告宣伝費"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"広告宣伝費"),
            "E1+E2+E3合計。変幻支援費含む"),
        row("販管費","フルフィルメント費(F)",
            lambda: sumifs_cat_period(R5_MONTHS,"フルフィルメント費"),
            lambda: sumifs_cat_period(R6_MONTHS,"フルフィルメント費"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"フルフィルメント費"),
            "F-001〜F-004"),
        row("販管費","システム費(G)",
            lambda: sumifs_cat_period(R5_MONTHS,"システム費"),
            lambda: sumifs_cat_period(R6_MONTHS,"システム費"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"システム費"),
            "G-001〜G-003"),
        row("販管費","支払手数料(G-2) ⚠️",
            lambda: sumifs_cat_period(R5_MONTHS,"支払手数料"),
            lambda: sumifs_cat_period(R6_MONTHS,"支払手数料"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"支払手数料"),
            "※未移行。財務会計¥7.1M/年"),
        row("販管費","管理費(I)",
            lambda: sumifs_cat_period(R5_MONTHS,"管理費"),
            lambda: sumifs_cat_period(R6_MONTHS,"管理費"),
            lambda: sumifs_cat_period(R7_MONTHS[:R7_MONTHS_ENTERED],"管理費"),
            "I-001〜I-017"),
        {"section":"販管費","label":"販管費合計","r5":"=C10+C11+C12+C13+C14","r6":"=D10+D11+D12+D13+D14","r7":"=E10+E11+E12+E13+E14",
         "conv":f"=IF(E15<>\"\",E15*{R7_CONV},\"\")","norm":"","note":"","is_pct":False,"highlight":"opex"},
        {"section":"sep","label":"","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":None},
        {"section":"EBIT","label":"EBIT（営業利益）","r5":"=C7-C15","r6":"=D7-D15","r7":"=E7-E15",
         "conv":f"=IF(E17<>\"\",E17*{R7_CONV},\"\")","norm":"","note":"","is_pct":False,"highlight":"ebit"},
        {"section":"EBIT","label":"EBIT率","r5":"=IFERROR(C17/C5,\"\")","r6":"=IFERROR(D17/D5,\"\")","r7":"=IFERROR(E17/E5,\"\")","conv":"","norm":"","note":"","is_pct":True,"highlight":None},
        row("EBITDA","＋減価償却費(I-016)",
            lambda: sumifs_code_period(R5_MONTHS,"I-016"),
            lambda: sumifs_code_period(R6_MONTHS,"I-016"),
            lambda: sumifs_code_period(R7_MONTHS[:R7_MONTHS_ENTERED],"I-016"),
            "加藤さんから月次取得が必要"),
        {"section":"EBITDA","label":"EBITDA","r5":"=C17+C19","r6":"=D17+D19","r7":"=E17+E19",
         "conv":f"=IF(E20<>\"\",E20*{R7_CONV},\"\")","norm":"","note":"","is_pct":False,"highlight":"ebitda"},
        {"section":"EBITDA","label":"EBITDA率","r5":"=IFERROR(C20/C5,\"\")","r6":"=IFERROR(D20/D5,\"\")","r7":"=IFERROR(E20/E5,\"\")","conv":"","norm":"","note":"","is_pct":True,"highlight":None},
        {"section":"sep","label":"","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":None},
        {"section":"norm","label":"── 正常化調整 ──","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":"norm_header"},
        row("正常化","＋成長支援フィー(E2-008)",
            lambda: sumifs_code_period(R5_MONTHS,"E2-008"),
            lambda: sumifs_code_period(R6_MONTHS,"E2-008"),
            lambda: sumifs_code_period(R7_MONTHS[:R7_MONTHS_ENTERED],"E2-008"),
            "¥300k×12=¥3.6M/年。M&A後確実カット"),
        row("正常化","＋撮影費(E3-001)",
            lambda: sumifs_code_period(R5_MONTHS,"E3-001"),
            lambda: sumifs_code_period(R6_MONTHS,"E3-001"),
            lambda: sumifs_code_period(R7_MONTHS[:R7_MONTHS_ENTERED],"E3-001"),
            "投資的支出。買い手判断"),
        row("正常化","＋海外広告費(E1-003)",
            lambda: sumifs_code_period(R5_MONTHS,"E1-003"),
            lambda: sumifs_code_period(R6_MONTHS,"E1-003"),
            lambda: sumifs_code_period(R7_MONTHS[:R7_MONTHS_ENTERED],"E1-003"),
            "越境EC投資。買い手判断"),
        row("正常化","＋M&A関連費用(K-004)",
            lambda: sumifs_code_period(R5_MONTHS,"K-004"),
            lambda: sumifs_code_period(R6_MONTHS,"K-004"),
            lambda: sumifs_code_period(R7_MONTHS[:R7_MONTHS_ENTERED],"K-004"),
            "一過性費用"),
        {"section":"norm","label":"±変幻支援費フィー分","r5":"","r6":"","r7":"","conv":"",
         "norm":"","note":"委託額−代替コスト。手動入力","is_pct":False,"highlight":None},
        {"section":"norm","label":"正常化調整合計","r5":"=C23+C24+C25+C26+C27","r6":"=D23+D24+D25+D26+D27","r7":"=E23+E24+E25+E26+E27",
         "conv":f"=IF(E28<>\"\",E28*{R7_CONV},\"\")","norm":"","note":"","is_pct":False,"highlight":"norm_sub"},
        {"section":"norm","label":"正常化EBITDA","r5":"=C20+C28","r6":"=D20+D28","r7":"=E20+E28",
         "conv":f"=IF(E29<>\"\",E29*{R7_CONV},\"\")","norm":f"=F29","note":"","is_pct":False,"highlight":"norm_ebitda"},
        {"section":"norm","label":"正常化EBITDA率","r5":"=IFERROR(C29/C5,\"\")","r6":"=IFERROR(D29/D5,\"\")","r7":"=IFERROR(E29/E5,\"\")","conv":"=IFERROR(F29/F5,\"\")","norm":"=IFERROR(G29/F5,\"\")","note":"","is_pct":True,"highlight":None},
        {"section":"sep","label":"","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":None},
        {"section":"ref","label":"── 参考指標 ──","r5":"","r6":"","r7":"","conv":"","norm":"","note":"","is_pct":False,"highlight":"norm_header"},
        {"section":"ref","label":"売上成長率(前期比)","r5":"","r6":"=IFERROR(D5/C5-1,\"\")","r7":"=IFERROR(F5/D5-1,\"\")","conv":"","norm":"","note":"R7は年率換算ベース","is_pct":True,"highlight":None},
    ]

    # ===== シートに書き込む =====
    ws.update(range_name="A1:H1",values=title)
    ws.update(range_name="A2:H2",values=note)
    ws.update(range_name="A3:H3",values=blank)
    ws.update(range_name="A4:H4",values=headers)

    data_rows=[]
    for i,rd in enumerate(ROWS):
        r=HEADER_ROW+1+i  # シート行番号
        if rd['section']=='sep':
            data_rows.append([""]*8)
            continue
        # conv/normの{r}を実際の行番号に置換
        conv=rd['conv'].replace("{r}",str(r)) if rd['conv'] else ""
        norm=rd['norm'].replace("{r}",str(r)) if rd['norm'] else ""
        data_rows.append([
            rd['label'],"",rd['r5'],rd['r6'],rd['r7'],conv,norm,rd['note']
        ])

    ws.update(range_name=f"A5:H{4+len(data_rows)}",values=data_rows,value_input_option="USER_ENTERED")

    # ===== フォーマット =====
    reqs=[]
    total_rows=4+len(data_rows)

    # タイトルマージ・書式
    reqs.append({"mergeCells":{"range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,"startColumnIndex":0,"endColumnIndex":8},"mergeType":"MERGE_ALL"}})
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,"startColumnIndex":0,"endColumnIndex":8},
        "cell":{"userEnteredFormat":{"backgroundColor":rgb(NAV),"textFormat":{"foregroundColor":rgb(WHITE),"bold":True,"fontSize":13},"horizontalAlignment":"CENTER"}},
        "fields":"userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"}})

    # 注記行
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":2,"startColumnIndex":0,"endColumnIndex":8},
        "cell":{"userEnteredFormat":{"backgroundColor":rgb(RED_LT),"textFormat":{"fontSize":9,"italic":True}}},
        "fields":"userEnteredFormat(backgroundColor,textFormat)"}})

    # ヘッダー行
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":3,"endRowIndex":4,"startColumnIndex":0,"endColumnIndex":8},
        "cell":{"userEnteredFormat":{"backgroundColor":rgb(TEAL),"textFormat":{"foregroundColor":rgb(WHITE),"bold":True},"horizontalAlignment":"CENTER","wrapStrategy":"WRAP"}},
        "fields":"userEnteredFormat(backgroundColor,textFormat,horizontalAlignment,wrapStrategy)"}})

    # データ行の書式（ハイライト）
    HIGHLIGHT_COLORS={
        "gross": BLUE_LT, "opex": GRAY, "ebit": YELLOW,
        "ebitda": ORANGE, "norm_header": NAV, "norm_sub": BLUE_LT,
        "norm_ebitda": GREEN,
    }
    for i,rd in enumerate(ROWS):
        r0=4+i  # 0-indexed
        if rd.get('highlight')=='norm_header':
            reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r0+1,"startColumnIndex":0,"endColumnIndex":8},
                "cell":{"userEnteredFormat":{"backgroundColor":rgb(NAV),"textFormat":{"foregroundColor":rgb(WHITE),"bold":True}}},
                "fields":"userEnteredFormat(backgroundColor,textFormat)"}})
        elif rd.get('highlight') in HIGHLIGHT_COLORS:
            c=HIGHLIGHT_COLORS[rd['highlight']]
            reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r0+1,"startColumnIndex":0,"endColumnIndex":8},
                "cell":{"userEnteredFormat":{"backgroundColor":rgb(c),"textFormat":{"bold":True}}},
                "fields":"userEnteredFormat(backgroundColor,textFormat)"}})

    # 通貨フォーマット (C〜G列、%行以外)
    pct_rows=[i for i,rd in enumerate(ROWS) if rd.get('is_pct')]
    for col_idx in range(2,7):
        for i,rd in enumerate(ROWS):
            if rd.get('section')=='sep': continue
            r0=4+i
            if i in pct_rows:
                reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r0+1,"startColumnIndex":col_idx,"endColumnIndex":col_idx+1},
                    "cell":{"userEnteredFormat":{"numberFormat":{"type":"PERCENT","pattern":"0.0%"}}},
                    "fields":"userEnteredFormat.numberFormat"}})
            else:
                reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r0+1,"startColumnIndex":col_idx,"endColumnIndex":col_idx+1},
                    "cell":{"userEnteredFormat":{"numberFormat":{"type":"CURRENCY","pattern":"¥#,##0"}}},
                    "fields":"userEnteredFormat.numberFormat"}})

    # 列幅
    col_widths=[240,8,130,130,130,130,130,220]
    for i,w in enumerate(col_widths):
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"COLUMNS","startIndex":i,"endIndex":i+1},"properties":{"pixelSize":w},"fields":"pixelSize"}})

    # 行高
    reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"ROWS","startIndex":3,"endIndex":4},"properties":{"pixelSize":50},"fields":"pixelSize"}})

    # フリーズ（タイトル行マージがあるためcolumnは0）
    reqs.append({"updateSheetProperties":{"properties":{"sheetId":sid,"gridProperties":{"frozenRowCount":4,"frozenColumnCount":0}},"fields":"gridProperties.frozenRowCount,gridProperties.frozenColumnCount"}})

    ss.batch_update({"requests":reqs})
    print(f"✅ {name} 作成完了 (gid={sid})")
    print(f"  データ行数: {len(data_rows)}")

if __name__=="__main__":
    main()
