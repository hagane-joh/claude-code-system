"""[運用]月次フロー シート作成"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

NAV     ={"red":0.122,"green":0.161,"blue":0.216}
WHITE   ={"red":1.0,"green":1.0,"blue":1.0}
GREEN   ={"red":0.851,"green":0.965,"blue":0.851}
YELLOW  ={"red":1.0,"green":0.976,"blue":0.820}
ORANGE  ={"red":1.0,"green":0.929,"blue":0.776}
BLUE_LT ={"red":0.878,"green":0.929,"blue":0.992}
GRAY_LT ={"red":0.937,"green":0.937,"blue":0.937}
RED_LT  ={"red":1.0,"green":0.800,"blue":0.800}
TEAL    ={"red":0.184,"green":0.502,"blue":0.502}

def rgb(c): return {"red":c["red"],"green":c["green"],"blue":c["blue"]}

def cell_fmt(bg=None, bold=False, color=None, align=None, wrap=None, size=None):
    fmt={}
    if bg:    fmt["backgroundColor"]=rgb(bg)
    if bold or color or size:
        tf={}
        if bold: tf["bold"]=True
        if color: tf["foregroundColor"]=rgb(color)
        if size: tf["fontSize"]=size
        fmt["textFormat"]=tf
    if align: fmt["horizontalAlignment"]=align
    if wrap:  fmt["wrapStrategy"]=wrap
    return fmt

def req_cell(sid, r0, r1, c0, c1, fmt):
    return {"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r1,
            "startColumnIndex":c0,"endColumnIndex":c1},
            "cell":{"userEnteredFormat":fmt},
            "fields":f"userEnteredFormat({','.join(fmt.keys())})"}}

def req_merge(sid, r0, r1, c0, c1):
    return {"mergeCells":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r1,
            "startColumnIndex":c0,"endColumnIndex":c1},"mergeType":"MERGE_ALL"}}

def req_border(sid, r0, r1, c0, c1, style="SOLID", width=1):
    b={"style":style,"width":width,"color":{"red":0.7,"green":0.7,"blue":0.7}}
    return {"updateBorders":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r1,
            "startColumnIndex":c0,"endColumnIndex":c1},
            "top":b,"bottom":b,"left":b,"right":b,"innerHorizontal":b,"innerVertical":b}}

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    name='[運用]月次フロー'
    existing=[ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws=ss.add_worksheet(title=name,rows=120,cols=8)
    sid=ws.id

    # ====== データ定義 ======
    # [step番号, 期日目安, ステップ名, 担当, 入力先シート, 科目コード, 手順詳細, チェック条件]
    STEPS=[
        # --- フェーズ1: 売上・売上原価 ---
        ("01","月初5日まで","売上の入力","比企","[P1]PL(発生)","A-001〜A-011",
         "ShopifyのEC売上・POPUP売上・卸売上を月次で入力。\n"
         "・A-001: ECグロス売上\n・A-002: ディスカウント（マイナス値）\n"
         "・A-003: 返品（マイナス値）\n・A-004〜A-011: チャネル別売上",
         "[R1]予実照合の「売上照合」行 → ✅ 許容差内"),
        ("02","月初10日まで","売上原価の入力（発生主義）","比企","[P1]PL(発生)","B-001〜B-008 / D-001〜D-005",
         "月末棚卸資産と前払金を確定させて入力。\n"
         "・D-001: 前月のD-002（期末棚卸）を期首に転記\n"
         "・D-002: 当月の月末棚卸高を入力\n"
         "・D-004: 発注済・未着商品の前払金を入力\n"
         "・D-005: 前月のD-004を期首前払金として転記\n"
         "・B-001: Matrixifyから国内EC原価を入力",
         "[R3]売上原価検算 → ✅ ±5%以内"),
        ("03","月初10日まで","製造費の入力（入出金主義）","比企","[P2]PL(入出金)","C-001 / C-002",
         "当月に支払った製造費（本生産・サンプル）を入力。\n"
         "・C-001: 本生産製造費（摘要欄に発注番号必須）\n"
         "・C-002: サンプル製造費\n"
         "※ [P2]は支払日基準。発注時の前払金はD-004で管理",
         "[R3]売上原価検算のC-001合計が製造費と一致"),
        # --- フェーズ2: 変幻自在費用（重要度高） ---
        ("04","月初10日まで","変幻支援費の入力","比企","[P1]PL(発生)","E2-001〜E2-009",
         "変幻自在の請求書②を確認し、項目ごとに分けて入力。\n"
         "・E2-001: 広告運用手数料（媒体費×15%）\n"
         "・E2-002: dfplus.io利用料（¥20,000固定）\n"
         "・E2-006: ショールーム利用費\n"
         "・E2-008: 成長支援フィー（¥300,000固定）\n"
         "・支出内容欄に「変幻自在」と必ず明記",
         "[R1]予実照合の「変幻支援費照合」→ 財務会計「事業成長支援費」と完全一致"),
        ("05","月初10日まで","広告費の入力","比企","[P1]PL(発生)","E1-001〜E1-003",
         "広告費を媒体・地域別に分解して入力。\n"
         "・E1-001: Meta広告（国内）\n"
         "・E1-002: Google広告（国内）\n"
         "・E1-003: Meta広告（海外）← M&A正常化加算戻し対象",
         "[R1]予実照合の「広告宣伝費照合」→ ✅"),
        # --- フェーズ3: 運営費 ---
        ("06","月初15日まで","フルフィルメント費の入力","比企","[P1]PL(発生)","F-001〜F-004",
         "倉庫・配送関連費用を入力。\n"
         "・F-001: 倉庫保管料\n"
         "・F-002: HYP（フルフィルメント管理費）\n"
         "・F-003: ECMSジャパン（越境）\n"
         "・F-004: 関税",
         "[R1]予実照合の「フルフィルメント費照合」→ ✅"),
        ("07","月初15日まで","システム費・支払手数料の入力","比企","[P1]PL(発生)","G-001〜G2-004",
         "Shopify/カツコ/リカスタマー等のシステム費と手数料。\n"
         "・G-001: リカスタマー\n"
         "・G-002: カツコ\n"
         "・G2-001: Shopify手数料\n"
         "・G2-002: 決済手数料\n"
         "※ Amex経費はAmex明細から分解して入力",
         "[R1]予実照合の「支払手数料照合」→ ✅"),
        ("08","月初15日まで","管理費の入力","比企","[P1]PL(発生)","I-001〜I-017",
         "本社・管理系費用を入力。\n"
         "・I-001: 役員報酬（比企）\n"
         "・I-006: 地代家賃\n"
         "・I-013: 租税公課（中間納税等含む）\n"
         "・I-016: 減価償却費（加藤さんから連絡待ち）\n"
         "※ I-004旅費・I-011接待はオーナー経費候補として備考欄に明記",
         "[R1]予実照合の「管理諸費照合」→ ✅"),
        ("09","月初20日まで","販促費・R&D費の入力","比企","[P1]PL(発生)","E3-001〜E3-005 / H-001",
         "撮影費・POPUP販促費・寄付等を入力。\n"
         "・E3-001: 撮影費（M&A正常化加算戻し対象）\n"
         "・E3-002: POPUP販促物制作費\n"
         "・H-001: サンプル製造費（R&D費として分類）",
         "目視確認のみ（照合グループなし）"),
        # --- フェーズ4: 照合・検証 ---
        ("10","月末まで","[R1]予実照合のチェック","比企","[R1]予実照合","全科目",
         "財務会計との差額を確認。\n"
         "・必須3点（売上・変幻支援費・支払手数料）は完全一致目標\n"
         "・🔴 乖離調査 の行はゼロに\n"
         "・D列（財務会計金額）を加藤さんの試算表から転記して照合実行",
         "全行「✅ 許容差内」または「⚠️ 要確認」のみ"),
        ("11","月末まで","[R3]売上原価検算のチェック","比企","[R3]売上原価検算","B/D/C科目",
         "棚卸3者照合式を確認。\n"
         "  期首棚卸(D-001) + 期首前払金(D-005) + 当期製造費(C-001) − 期末前払金(D-004) − 期末棚卸(D-002)\n"
         "  = 管理会計計算売上原価\n"
         "これが財務会計の売上原価±5%以内であることを確認",
         "[R3]ステータス列 → ✅（±5%以内）"),
        ("12","翌月初旬","[M3]正常化EBITDAの更新確認","羽金","[M3]正常化EBITDA","全科目",
         "月次累計の正常化EBITDAトレンドを確認。\n"
         "・P列（年度累計）で正常化EBITDA率が改善しているか確認\n"
         "・M&A正常化加算戻し項目（E1-003・E2-008・E3-001等）を確認",
         "正常化EBITDA率が目標値に近づいていること"),
    ]

    MONTHS=["2025-10","2025-11","2025-12","2026-01","2026-02","2026-03",
            "2026-04","2026-05","2026-06","2026-07","2026-08","2026-09"]

    # ====== タイトル行 ======
    ws.update(range_name="A1:H1",values=[["[運用]月次フロー — 管理会計PL 月次運用チェックリスト","","","","","","",""]])
    ws.update(range_name="A2:H2",values=[["Step","期日目安","ステップ名","担当","入力先","対象科目","手順詳細","完了確認条件"]])

    # ====== データ行 ======
    data_rows=[]
    row_map={}  # step→row index (0-based)
    for step in STEPS:
        idx=len(data_rows)
        row_map[step[0]]=3+idx  # 1-indexed sheet row
        data_rows.append(list(step))
    ws.update(range_name=f"A3:H{2+len(STEPS)}",values=data_rows)

    # ====== 月次チェックテーブル ======
    chk_start=3+len(STEPS)+1
    ws.update(range_name=f"A{chk_start}",values=[["月次チェックシート"]])

    chk_hdr=["Step","ステップ名"]+MONTHS
    ws.update(range_name=f"A{chk_start+1}:N{chk_start+1}",values=[chk_hdr])

    chk_data=[]
    for step in STEPS:
        row=["Step "+step[0], step[2]]+[""]*12
        chk_data.append(row)
    ws.update(range_name=f"A{chk_start+2}:N{chk_start+1+len(STEPS)}",values=chk_data)

    # ====== フォーマット ======
    reqs=[]

    # タイトル
    reqs.append(req_merge(sid,0,1,0,8))
    reqs.append(req_cell(sid,0,1,0,8,cell_fmt(bg=NAV,bold=True,color=WHITE,align="CENTER",size=12)))

    # ヘッダー行
    reqs.append(req_cell(sid,1,2,0,8,cell_fmt(bg=TEAL,bold=True,color=WHITE,align="CENTER")))

    # ステップ行の色分け
    step_colors={
        "01":BLUE_LT,"02":BLUE_LT,"03":BLUE_LT,   # 売上・原価フェーズ
        "04":ORANGE, "05":ORANGE,                    # 変幻・広告フェーズ
        "06":GREEN,  "07":GREEN,  "08":GREEN,"09":GREEN,  # 運営費フェーズ
        "10":YELLOW, "11":YELLOW, "12":YELLOW,       # 照合・確認フェーズ
    }
    for step in STEPS:
        r=row_map[step[0]]-1  # 0-based
        color=step_colors.get(step[0],WHITE)
        reqs.append(req_cell(sid,r,r+1,0,2,cell_fmt(bg=color,align="CENTER")))
        reqs.append(req_cell(sid,r,r+1,6,7,cell_fmt(wrap="WRAP")))  # 手順詳細折り返し

    # 月次チェックヘッダー
    chk_h_r=chk_start-1
    reqs.append(req_merge(sid,chk_h_r,chk_h_r+1,0,14))
    reqs.append(req_cell(sid,chk_h_r,chk_h_r+1,0,14,cell_fmt(bg=NAV,bold=True,color=WHITE,align="CENTER")))
    reqs.append(req_cell(sid,chk_h_r+1,chk_h_r+2,0,14,cell_fmt(bg=TEAL,bold=True,color=WHITE,align="CENTER")))

    # 月次チェック行の色
    for i,step in enumerate(STEPS):
        r=chk_start+1+i  # 1-indexed
        r0=r-1
        color=step_colors.get(step[0],WHITE)
        reqs.append(req_cell(sid,r0,r0+1,0,2,cell_fmt(bg=color)))
        # 月別チェックセルの条件付き書式は別途

    # 列幅
    col_widths=[50,100,200,80,150,130,350,200]
    for i,w in enumerate(col_widths):
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"COLUMNS",
            "startIndex":i,"endIndex":i+1},"properties":{"pixelSize":w},"fields":"pixelSize"}})

    # 行高（手順詳細行を広く）
    for step in STEPS:
        r=row_map[step[0]]-1
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"ROWS",
            "startIndex":r,"endIndex":r+1},"properties":{"pixelSize":100},"fields":"pixelSize"}})

    # フリーズ
    reqs.append({"updateSheetProperties":{"properties":{"sheetId":sid,
        "gridProperties":{"frozenRowCount":2,"frozenColumnCount":0}},
        "fields":"gridProperties.frozenRowCount,gridProperties.frozenColumnCount"}})

    # 月次チェックテーブルのデータバリデーション（完了フラグ）
    reqs.append({"setDataValidation":{"range":{"sheetId":sid,
        "startRowIndex":chk_start+1,"endRowIndex":chk_start+1+len(STEPS),
        "startColumnIndex":2,"endColumnIndex":14},
        "rule":{"condition":{"type":"ONE_OF_LIST","values":[
            {"userEnteredValue":"✅"},{"userEnteredValue":"⚠️"},{"userEnteredValue":"🔴"},{"userEnteredValue":""}]},
        "showCustomUi":True,"strict":False}}})

    # 完了セルをグリーンにする条件付き書式
    reqs.append({"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,
        "startRowIndex":chk_start+1,"endRowIndex":chk_start+1+len(STEPS),
        "startColumnIndex":2,"endColumnIndex":14}],
        "booleanRule":{"condition":{"type":"TEXT_EQ","values":[{"userEnteredValue":"✅"}]},
        "format":{"backgroundColor":rgb(GREEN)}}},"index":0}})
    reqs.append({"addConditionalFormatRule":{"rule":{"ranges":[{"sheetId":sid,
        "startRowIndex":chk_start+1,"endRowIndex":chk_start+1+len(STEPS),
        "startColumnIndex":2,"endColumnIndex":14}],
        "booleanRule":{"condition":{"type":"TEXT_EQ","values":[{"userEnteredValue":"🔴"}]},
        "format":{"backgroundColor":rgb(RED_LT)}}},"index":1}})

    ss.batch_update({"requests":reqs})
    print(f"✅ {name} 作成完了 (gid={sid})")
    print(f"  ステップ数: {len(STEPS)}")
    print(f"  月次チェックテーブル: {len(STEPS)} step × 12ヶ月")

if __name__=="__main__":
    main()
