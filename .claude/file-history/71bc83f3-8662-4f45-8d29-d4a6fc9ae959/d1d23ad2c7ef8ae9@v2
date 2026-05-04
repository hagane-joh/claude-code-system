"""
[M1]科目マスタ シート作成スクリプト
M1 v1.3 最終確定版 85科目をGSSに書き込む
"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    'https://spreadsheets.google.com/feeds',
    'https://www.googleapis.com/auth/drive'
]
SPREADSHEET_ID = '1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
SHEET_NAME = '[M1]科目マスタ'

# ---------------------------------------------------------------
# 全85科目データ
# [セクション, 科目コード, 大分類, 中分類, 科目名, 財務会計対応科目,
#  チャネル, タグ, 変幻自在フラグ, M&A正常化フラグ, 備考]
# ---------------------------------------------------------------
DATA = [
    # A. 売上 (11)
    ["A. 売上","A-001","売上","国内EC","ECグロス売上","売上高(一部)","EC-JP","","FALSE","FALSE","Shopifyより取得"],
    ["A. 売上","A-002","売上","国内EC","ディスカウント","売上値引戻り高(一部)","EC-JP","","FALSE","FALSE","控除項目(マイナス)"],
    ["A. 売上","A-003","売上","国内EC","返品","売上値引戻り高(一部)","EC-JP","","FALSE","FALSE","控除項目(マイナス)"],
    ["A. 売上","A-004","売上","国内EC","国内ECネット売上","売上高(一部)","EC-JP","","FALSE","FALSE","主要KPI"],
    ["A. 売上","A-005","売上","国内EC","配送料(顧客負担)","売上高(一部)","EC-JP","","FALSE","FALSE",""],
    ["A. 売上","A-006","売上","越境EC","越境ECネット売上","売上高(一部)","EC-OS","","FALSE","FALSE",""],
    ["A. 売上","A-007","売上","越境EC","配送料(顧客負担・海外)","売上高(一部)","EC-OS","","FALSE","FALSE",""],
    ["A. 売上","A-008","売上","POPUP","POPUP売上(百貨店)","売上高(一部)","POPUP","","FALSE","FALSE","発生主義・入出金の2軸"],
    ["A. 売上","A-009","売上","POPUP","POPUP売上(自社展示会)","売上高(一部)","POPUP","","FALSE","FALSE",""],
    ["A. 売上","A-010","売上","卸","卸売上","売上高(一部)","WHL","","FALSE","FALSE","旧「セレクト」系・ECモール系を統合"],
    ["A. 売上","A-011","売上","その他","その他売上","売上高(一部)","都度","","FALSE","FALSE","金額軽微"],
    # B. 売上原価/発生PL用 (8)
    ["B. 売上原価(発生PL用)","B-001","売上原価","発生PL用","国内EC売上原価(実績)","商品仕入高(一部)+発送配達費(一部)","EC-JP","","FALSE","FALSE","Matrixify個別積上げ"],
    ["B. 売上原価(発生PL用)","B-002","売上原価","発生PL用","国内EC売上原価(予測)","—","EC-JP","","FALSE","FALSE","予測原価率×国内ECネット売上"],
    ["B. 売上原価(発生PL用)","B-003","売上原価","発生PL用","越境EC売上原価(実績)","商品仕入高(一部)+発送配達費(一部)","EC-OS","","FALSE","FALSE",""],
    ["B. 売上原価(発生PL用)","B-004","売上原価","発生PL用","越境EC売上原価(予測)","—","EC-OS","","FALSE","FALSE",""],
    ["B. 売上原価(発生PL用)","B-005","売上原価","発生PL用","POPUP売上原価(実績)","商品仕入高(一部)","POPUP","","FALSE","FALSE","発注実績積上げ"],
    ["B. 売上原価(発生PL用)","B-006","売上原価","発生PL用","POPUP売上原価(予測)","—","POPUP","","FALSE","FALSE","40%×POPUP売上"],
    ["B. 売上原価(発生PL用)","B-007","売上原価","発生PL用","卸売上原価(実績)","商品仕入高(一部)","WHL","","FALSE","FALSE","発注実績積上げ"],
    ["B. 売上原価(発生PL用)","B-008","売上原価","発生PL用","卸売上原価(予測)","—","WHL","","FALSE","FALSE","40%×卸売上"],
    # C. 製造費/入出金PL用 (2)
    ["C. 製造費(入出金PL用)","C-001","製造費","入出金PL用","製造費(本生産)","商品仕入高","都度","","FALSE","FALSE","支払発生時に計上。摘要欄に発注番号必須"],
    ["C. 製造費(入出金PL用)","C-002","製造費","入出金PL用","製造費(サンプル)","サンプル仕入(一部)","HQ","","FALSE","FALSE","R&D費として集計"],
    # D. B/S棚卸資産・前払金 (5)
    ["D. B/S棚卸資産・前払金","D-001","B/S棚卸・前払金","棚卸資産","期首棚卸高","期首棚卸高","","","FALSE","FALSE","前月の期末値を引継ぎ"],
    ["D. B/S棚卸資産・前払金","D-002","B/S棚卸・前払金","棚卸資産","期末棚卸高","期末棚卸高","","","FALSE","FALSE","月次棚卸データから入力"],
    ["D. B/S棚卸資産・前払金","D-003","B/S棚卸・前払金","棚卸資産","棚卸減耗・評価減","—","","","FALSE","FALSE","現状ゼロ。枠のみ"],
    ["D. B/S棚卸資産・前払金","D-004","B/S棚卸・前払金","前払金","期末前払金(発注済未納品)","前渡金 or 仮払金","","","FALSE","FALSE","月末に算出してB/S計上"],
    ["D. B/S棚卸資産・前払金","D-005","B/S棚卸・前払金","前払金","期首前払金","—","","","FALSE","FALSE","前月の期末前払金を引継ぎ"],
    # E-1. 広告費(媒体費) (3)
    ["E-1. 広告費(媒体費)","E1-001","広告宣伝費","広告費(媒体費)","広告費/Meta広告(国内)","広告宣伝費(一部)","EC-JP","費用","FALSE","FALSE",""],
    ["E-1. 広告費(媒体費)","E1-002","広告宣伝費","広告費(媒体費)","広告費/Google広告(国内)","広告宣伝費(一部)","EC-JP","費用","FALSE","FALSE",""],
    ["E-1. 広告費(媒体費)","E1-003","広告宣伝費","広告費(媒体費)","広告費/Meta広告(海外)","広告宣伝費(一部)","EC-OS","投資","FALSE","TRUE",""],
    # E-2. 変幻支援費 (9)
    ["E-2. 変幻支援費","E2-001","広告宣伝費","変幻支援費","変幻支援費/広告運用手数料","事業成長支援費(一部)","EC-JP","費用","TRUE","FALSE","媒体費×15%"],
    ["E-2. 変幻支援費","E2-002","広告宣伝費","変幻支援費","変幻支援費/dfplus.io利用料","事業成長支援費(一部)","EC-JP","費用","TRUE","FALSE","¥20,000固定"],
    ["E-2. 変幻支援費","E2-003","広告宣伝費","変幻支援費","変幻支援費/キャンペーン企画支援","事業成長支援費(一部)","EC-JP","費用","TRUE","FALSE","内製化候補"],
    ["E-2. 変幻支援費","E2-004","広告宣伝費","変幻支援費","変幻支援費/WWDメディア掲載料","事業成長支援費(一部)","HQ","投資","TRUE","TRUE","カット候補"],
    ["E-2. 変幻支援費","E2-005","広告宣伝費","変幻支援費","変幻支援費/コーディング費用","事業成長支援費(一部)","EC-JP","費用","TRUE","FALSE","内製化候補"],
    ["E-2. 変幻支援費","E2-006","広告宣伝費","変幻支援費","変幻支援費/ショールーム利用費","事業成長支援費(一部)","POPUP","投資","TRUE","TRUE","~¥100,000/月。カット候補"],
    ["E-2. 変幻支援費","E2-007","広告宣伝費","変幻支援費","変幻支援費/ポップアップ業務","事業成長支援費(一部)","POPUP","費用","TRUE","FALSE","~¥200,000/月。内製化候補"],
    ["E-2. 変幻支援費","E2-008","広告宣伝費","変幻支援費","変幻支援費/成長支援フィー","事業成長支援費(一部)","HQ","投資","TRUE","TRUE","¥300,000固定。M&A後カット確定。年¥3,600,000加算戻し"],
    ["E-2. 変幻支援費","E2-009","広告宣伝費","変幻支援費","変幻支援費/その他","事業成長支援費(一部)","都度","都度","TRUE","FALSE","都度分類"],
    # E-3. 販促費 (5)
    ["E-3. 販促費","E3-001","広告宣伝費","販促費","販促費/撮影費","撮影費","HQ","投資","FALSE","TRUE",""],
    ["E-3. 販促費","E3-002","広告宣伝費","販促費","販促費/POPUP販促物制作費","広告宣伝費(一部) or 管理諸費(一部)","POPUP","費用","FALSE","FALSE",""],
    ["E-3. 販促費","E3-003","広告宣伝費","販促費","販促費/サンプルその他","サンプル仕入(一部)","HQ","投資","FALSE","FALSE",""],
    ["E-3. 販促費","E3-004","広告宣伝費","販促費","販促費/寄付金・スポンサー","寄付金","HQ","投資","FALSE","FALSE",""],
    ["E-3. 販促費","E3-005","広告宣伝費","販促費","販促費/その他販促費","管理諸費(一部)","都度","都度","FALSE","FALSE",""],
    # F. フルフィルメント費 (4)
    ["F. フルフィルメント費","F-001","フルフィルメント費","","フルフィルメント費/倉庫保管料","発送配達費(一部)","EC-JP","費用","FALSE","FALSE",""],
    ["F. フルフィルメント費","F-002","フルフィルメント費","","フルフィルメント費/フルフィルメント管理費(HYP)","発送配達費(一部)","EC-JP","費用","FALSE","FALSE",""],
    ["F. フルフィルメント費","F-003","フルフィルメント費","","フルフィルメント費/フルフィルメント管理費(ECMSジャパン)","発送配達費(一部)","EC-OS","費用","FALSE","FALSE",""],
    ["F. フルフィルメント費","F-004","フルフィルメント費","","フルフィルメント費/関税","発送配達費(一部)","EC-OS","費用","FALSE","FALSE",""],
    # G. システム費 (3)
    ["G. システム費","G-001","システム費","","システム費/ECシステム運用費(リカスタマー)","管理諸費(一部)","EC-JP","費用","FALSE","FALSE","Amex経由"],
    ["G. システム費","G-002","システム費","","システム費/ECシステム運用費(カツコ)","管理諸費(一部)","EC-JP","費用","FALSE","FALSE","Amex経由"],
    ["G. システム費","G-003","システム費","","システム費/システム利用料(その他)","管理諸費(一部)","HQ","費用","FALSE","FALSE","Amex経由。都度判断"],
    # G-2. 支払手数料 (4)
    ["G-2. 支払手数料","G2-001","支払手数料","","支払手数料/Shopify手数料","支払手数料(一部)","EC-JP","費用","FALSE","FALSE","Shopifyトランザクション手数料"],
    ["G-2. 支払手数料","G2-002","支払手数料","","支払手数料/決済手数料","支払手数料(一部)","EC-JP","費用","FALSE","FALSE","クレジットカード決済手数料"],
    ["G-2. 支払手数料","G2-003","支払手数料","","支払手数料/プラットフォーム手数料(越境)","支払手数料(一部)","EC-OS","費用","FALSE","FALSE","越境ECプラットフォーム手数料"],
    ["G-2. 支払手数料","G2-004","支払手数料","","支払手数料/その他手数料","支払手数料(一部)","HQ","費用","FALSE","FALSE","銀行振込手数料等"],
    # H. R&D費 (1)
    ["H. R&D費","H-001","R&D費","","R&D費/サンプル製造費","サンプル仕入(一部)","HQ","投資","FALSE","FALSE",""],
    # I. 管理費(本社費) (17)
    ["I. 管理費(本社費)","I-001","管理費","","管理費/役員報酬(比企)","役員報酬","HQ","費用","FALSE","FALSE","市場相場=現状水準のため正常化調整ゼロ"],
    ["I. 管理費(本社費)","I-002","管理費","","管理費/法定福利費","法定福利費","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-003","管理費","","管理費/厚生費","厚生費","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-004","管理費","","管理費/旅費交通費","旅費交通費","HQ","費用","FALSE","FALSE","オーナー経費候補"],
    ["I. 管理費(本社費)","I-005","管理費","","管理費/通信費","通信交通費(一部)","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-006","管理費","","管理費/地代家賃","地代家賃","HQ","費用","FALSE","FALSE","月次変動あり"],
    ["I. 管理費(本社費)","I-007","管理費","","管理費/賃借料","賃借料","HQ","費用","FALSE","FALSE","ショールーム等"],
    ["I. 管理費(本社費)","I-008","管理費","","管理費/修繕費","修繕費","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-009","管理費","","管理費/消耗品費(事務用)","事務用消耗品費","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-010","管理費","","管理費/消耗品費(一般)","消耗品費","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-011","管理費","","管理費/接待交際費","接待交際費","HQ","費用","FALSE","FALSE","オーナー経費候補"],
    ["I. 管理費(本社費)","I-012","管理費","","管理費/保険料","保険料","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-013","管理費","","管理費/租税公課","租税公課","HQ","費用","FALSE","FALSE","中間納税等含む"],
    ["I. 管理費(本社費)","I-014","管理費","","管理費/雑費","雑費","HQ","費用","FALSE","FALSE","オーナー経費候補"],
    ["I. 管理費(本社費)","I-015","管理費","","管理費/会計事務所費用(加藤)","管理諸費(一部) or 支払手数料(一部)","HQ","費用","FALSE","FALSE",""],
    ["I. 管理費(本社費)","I-016","管理費","","管理費/減価償却費","減価償却費","HQ","費用","FALSE","FALSE","現状¥677,096/年。EBITDA加算対象"],
    ["I. 管理費(本社費)","I-017","管理費","","管理費/貸倒償却","貸倒償却","HQ","費用","FALSE","FALSE",""],
    # J. 営業外損益 (4)
    ["J. 営業外損益","J-001","営業外損益","","受取利息","受取利息","","","FALSE","FALSE",""],
    ["J. 営業外損益","J-002","営業外損益","","支払利息","支払利息","","","FALSE","FALSE","現状ゼロ"],
    ["J. 営業外損益","J-003","営業外損益","","雑収入(営業外)","雑収入","","","FALSE","FALSE",""],
    ["J. 営業外損益","J-004","営業外損益","","雑損失(営業外)","—","","","FALSE","FALSE",""],
    # K. 特別損益 (5)
    ["K. 特別損益","K-001","特別損益","","固定資産売却益","固定資産売却収入","","—","FALSE","FALSE",""],
    ["K. 特別損益","K-002","特別損益","","固定資産売却損","—","","—","FALSE","FALSE",""],
    ["K. 特別損益","K-003","特別損益","","訴訟関連費用","—","","投資","FALSE","FALSE",""],
    ["K. 特別損益","K-004","特別損益","","M&A関連費用","—","","投資","FALSE","TRUE",""],
    ["K. 特別損益","K-005","特別損益","","その他特別損失","—","","都度","FALSE","FALSE",""],
    # L. 税金等 (2)
    ["L. 税金等","L-001","税金等","","法人税・住民税・事業税","法人税、住民税及び事業税","","","FALSE","FALSE",""],
    ["L. 税金等","L-002","税金等","","法人税等調整額","法人税等調整額","","","FALSE","FALSE",""],
    # M. PL対象外 (2)
    ["M. PL対象外","M-001","PL対象外","","カード引き落とし(Amex振替)","—","","","FALSE","FALSE","集計除外。二重計上防止"],
    ["M. PL対象外","M-002","PL対象外","","立替金","—","","","FALSE","FALSE","回収予定。B/S管理"],
]

HEADER = ["セクション","科目コード","大分類","中分類","科目名","財務会計対応科目","チャネル","タグ","変幻自在フラグ","M&A正常化フラグ","備考"]

# セクション別カラー (RGBA 0-1)
SECTION_COLORS = {
    "A. 売上":                  {"red": 0.918, "green": 0.961, "blue": 0.984},
    "B. 売上原価(発生PL用)":    {"red": 0.918, "green": 0.980, "blue": 0.933},
    "C. 製造費(入出金PL用)":    {"red": 0.996, "green": 0.976, "blue": 0.906},
    "D. B/S棚卸資産・前払金":   {"red": 0.961, "green": 0.937, "blue": 0.984},
    "E-1. 広告費(媒体費)":      {"red": 0.996, "green": 0.957, "blue": 0.906},
    "E-2. 変幻支援費":          {"red": 0.992, "green": 0.922, "blue": 0.816},
    "E-3. 販促費":              {"red": 0.992, "green": 0.910, "blue": 0.910},
    "F. フルフィルメント費":     {"red": 0.910, "green": 0.976, "blue": 0.969},
    "G. システム費":            {"red": 0.878, "green": 0.957, "blue": 0.949},
    "G-2. 支払手数料":          {"red": 0.941, "green": 1.000, "blue": 0.941},
    "H. R&D費":                 {"red": 0.969, "green": 0.878, "blue": 1.000},
    "I. 管理費(本社費)":        {"red": 0.918, "green": 0.937, "blue": 0.961},
    "J. 営業外損益":            {"red": 0.949, "green": 0.953, "blue": 0.957},
    "K. 特別損益":              {"red": 0.992, "green": 0.976, "blue": 0.808},
    "L. 税金等":                {"red": 0.941, "green": 0.902, "blue": 1.000},
    "M. PL対象外":              {"red": 0.961, "green": 0.961, "blue": 0.961},
}

HEADER_BG   = {"red": 0.122, "green": 0.161, "blue": 0.216}  # #1F2937 dark
WHITE       = {"red": 1.0,   "green": 1.0,   "blue": 1.0}
ORANGE      = {"red": 1.0,   "green": 0.596, "blue": 0.0}     # 変幻自在
NAVY        = {"red": 0.102, "green": 0.227, "blue": 0.361}   # M&A正常化


def rgb(c):
    return {"red": c["red"], "green": c["green"], "blue": c["blue"]}


def cell_color_req(sheet_id, row, col, color):
    return {
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": row, "endRowIndex": row+1,
                      "startColumnIndex": col, "endColumnIndex": col+1},
            "cell": {"userEnteredFormat": {"backgroundColor": rgb(color)}},
            "fields": "userEnteredFormat.backgroundColor"
        }
    }


def row_bg_req(sheet_id, row, color):
    return {
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": row, "endRowIndex": row+1,
                      "startColumnIndex": 0, "endColumnIndex": 11},
            "cell": {"userEnteredFormat": {"backgroundColor": rgb(color)}},
            "fields": "userEnteredFormat.backgroundColor"
        }
    }


def main():
    creds = Credentials.from_service_account_file("credentials/service-account.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SPREADSHEET_ID)

    # 既存シートを削除して再作成
    existing = [ws.title for ws in ss.worksheets()]
    if SHEET_NAME in existing:
        ss.del_worksheet(ss.worksheet(SHEET_NAME))
        print(f"既存シート '{SHEET_NAME}' を削除")

    ws = ss.add_worksheet(title=SHEET_NAME, rows=100, cols=11)
    sheet_id = ws.id
    print(f"シート作成: {SHEET_NAME} (gid={sheet_id})")

    # データ書き込み
    all_rows = [HEADER] + DATA
    ws.update("A1", all_rows, value_input_option="USER_ENTERED")
    print(f"データ書き込み完了: ヘッダー1行 + データ{len(DATA)}行")

    # ---------------------------------------------------------------
    # 書式設定 (batch_update)
    # ---------------------------------------------------------------
    requests = []

    # 1. ヘッダー行: 背景ダーク・白文字・太字
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 1,
                      "startColumnIndex": 0, "endColumnIndex": 11},
            "cell": {"userEnteredFormat": {
                "backgroundColor": rgb(HEADER_BG),
                "textFormat": {"foregroundColor": rgb(WHITE), "bold": True}
            }},
            "fields": "userEnteredFormat(backgroundColor,textFormat)"
        }
    })

    # 2. セクション別背景色
    for i, row in enumerate(DATA):
        section = row[0]
        color = SECTION_COLORS.get(section, {"red": 1.0, "green": 1.0, "blue": 1.0})
        row_idx = i + 1  # 0-indexed, row 0 is header
        requests.append(row_bg_req(sheet_id, row_idx, color))

    # 3. 変幻自在フラグTRUEの行: I列(index 8)をオレンジ
    for i, row in enumerate(DATA):
        if row[8] == "TRUE":
            requests.append(cell_color_req(sheet_id, i+1, 8, ORANGE))

    # 4. M&A正常化フラグTRUEの行: J列(index 9)をネイビー + 白文字
    for i, row in enumerate(DATA):
        if row[9] == "TRUE":
            requests.append({
                "repeatCell": {
                    "range": {"sheetId": sheet_id, "startRowIndex": i+1, "endRowIndex": i+2,
                              "startColumnIndex": 9, "endColumnIndex": 10},
                    "cell": {"userEnteredFormat": {
                        "backgroundColor": rgb(NAVY),
                        "textFormat": {"foregroundColor": rgb(WHITE)}
                    }},
                    "fields": "userEnteredFormat(backgroundColor,textFormat)"
                }
            })

    # 5. ヘッダー行・最初の2列を固定
    requests.append({
        "updateSheetProperties": {
            "properties": {
                "sheetId": sheet_id,
                "gridProperties": {"frozenRowCount": 1, "frozenColumnCount": 2}
            },
            "fields": "gridProperties.frozenRowCount,gridProperties.frozenColumnCount"
        }
    })

    # 6. 全列フィルター設定
    requests.append({
        "setBasicFilter": {
            "filter": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 0,
                    "endRowIndex": len(DATA) + 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": 11
                }
            }
        }
    })

    # 7. 列幅の最適化
    col_widths = [160, 90, 100, 120, 280, 220, 70, 80, 110, 120, 260]
    for idx, width in enumerate(col_widths):
        requests.append({
            "updateDimensionProperties": {
                "range": {"sheetId": sheet_id, "dimension": "COLUMNS",
                          "startIndex": idx, "endIndex": idx+1},
                "properties": {"pixelSize": width},
                "fields": "pixelSize"
            }
        })

    ss.batch_update({"requests": requests})
    print("書式設定完了")

    # 結果確認
    url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit#gid={sheet_id}"
    print(f"\n✅ 作成完了")
    print(f"URL: {url}")
    print(f"科目数: {len(DATA)}科目")

    # 変幻自在・M&A正常化の集計確認
    henshin = sum(1 for r in DATA if r[8] == "TRUE")
    ma_norm = sum(1 for r in DATA if r[9] == "TRUE")
    print(f"変幻自在フラグTRUE: {henshin}科目")
    print(f"M&A正常化フラグTRUE: {ma_norm}科目")
    print(f"gid: {sheet_id}")


if __name__ == "__main__":
    main()
