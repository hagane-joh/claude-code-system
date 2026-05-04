"""
[P1]PL(発生) シート作成スクリプト
月次入力・集計シート。科目コード入力→VLOOKUP自動補完設計。
"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    'https://spreadsheets.google.com/feeds',
    'https://www.googleapis.com/auth/drive'
]
SPREADSHEET_ID = '1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
SHEET_NAME = '[P1]PL(発生)'
M1_SHEET = '[M1]科目マスタ'
DATA_ROWS = 500  # 事前にフォーミュラを展開する行数

HEADER = [
    "年月",       # A
    "日付",       # B
    "科目コード", # C  ← ドロップダウン
    "大分類",     # D  ← VLOOKUP自動
    "中分類",     # E  ← VLOOKUP自動
    "科目名",     # F  ← VLOOKUP自動
    "チャネル",   # G  ← VLOOKUP自動
    "タグ",       # H  ← VLOOKUP自動
    "変幻自在フラグ", # I ← VLOOKUP自動
    "支出内容(摘要)", # J ← 手入力
    "予測額",     # K  ← 手入力
    "実績額",     # L  ← 手入力
    "差額",       # M  ← 自動(=L-K)
    "財務会計照合グループ", # N ← 手入力
    "備考",       # O  ← 手入力
]

# カラー定義
HEADER_BG   = {"red": 0.122, "green": 0.161, "blue": 0.216}  # #1F2937
WHITE       = {"red": 1.0,   "green": 1.0,   "blue": 1.0}
ORANGE_LIGHT = {"red": 1.0,  "green": 0.878, "blue": 0.706}  # 変幻自在行ハイライト
YELLOW_LIGHT = {"red": 1.0,  "green": 0.980, "blue": 0.820}  # 差額マイナス警告(条件付き)
FORMULA_BG  = {"red": 0.949, "green": 0.969, "blue": 0.992}  # 自動列（薄青）
INPUT_BG    = {"red": 1.0,   "green": 1.0,   "blue": 1.0}    # 入力列（白）


def rgb(c):
    return {"red": c["red"], "green": c["green"], "blue": c["blue"]}


def main():
    creds = Credentials.from_service_account_file("credentials/service-account.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SPREADSHEET_ID)

    # 既存シートを削除して再作成
    existing = [ws.title for ws in ss.worksheets()]
    if SHEET_NAME in existing:
        ss.del_worksheet(ss.worksheet(SHEET_NAME))
        print(f"既存シート '{SHEET_NAME}' を削除")

    ws = ss.add_worksheet(title=SHEET_NAME, rows=DATA_ROWS + 2, cols=15)
    sheet_id = ws.id
    print(f"シート作成: {SHEET_NAME} (gid={sheet_id})")

    # ---------------------------------------------------------------
    # データ書き込み
    # ---------------------------------------------------------------
    # ヘッダー行
    ws.update(range_name="A1:O1", values=[HEADER])

    # 行2〜DATA_ROWS+1: フォーミュラ展開
    formula_rows = []
    for i in range(2, DATA_ROWS + 2):
        row = [
            "",   # A: 年月 (手入力)
            "",   # B: 日付 (手入力)
            "",   # C: 科目コード (ドロップダウン)
            # D: 大分類 VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,2,FALSE)),\"\")",
            # E: 中分類 VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,3,FALSE)),\"\")",
            # F: 科目名 VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,4,FALSE)),\"\")",
            # G: チャネル VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,6,FALSE)),\"\")",
            # H: タグ VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,7,FALSE)),\"\")",
            # I: 変幻自在フラグ VLOOKUP
            f"=IFERROR(IF(C{i}=\"\",\"\",VLOOKUP(C{i},'[M1]科目マスタ'!$B:$K,8,FALSE)),\"\")",
            "",   # J: 支出内容 (手入力)
            "",   # K: 予測額 (手入力)
            "",   # L: 実績額 (手入力)
            # M: 差額
            f"=IF(AND(K{i}<>\"\",L{i}<>\"\"),L{i}-K{i},\"\")",
            "",   # N: 財務会計照合グループ (手入力)
            "",   # O: 備考 (手入力)
        ]
        formula_rows.append(row)

    ws.update(range_name=f"A2:O{DATA_ROWS+1}", values=formula_rows, value_input_option="USER_ENTERED")
    print(f"フォーミュラ展開: {DATA_ROWS}行")

    # ---------------------------------------------------------------
    # 書式設定
    # ---------------------------------------------------------------
    requests = []

    # 1. ヘッダー行: ダーク背景・白文字・太字
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 1,
                      "startColumnIndex": 0, "endColumnIndex": 15},
            "cell": {"userEnteredFormat": {
                "backgroundColor": rgb(HEADER_BG),
                "textFormat": {"foregroundColor": rgb(WHITE), "bold": True},
                "horizontalAlignment": "CENTER"
            }},
            "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"
        }
    })

    # 2. 自動補完列（D〜I）: 薄青背景（編集不要を示す）
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 1, "endRowIndex": DATA_ROWS + 1,
                      "startColumnIndex": 3, "endColumnIndex": 9},
            "cell": {"userEnteredFormat": {"backgroundColor": rgb(FORMULA_BG)}},
            "fields": "userEnteredFormat.backgroundColor"
        }
    })

    # 3. M列（差額）: 薄青背景
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 1, "endRowIndex": DATA_ROWS + 1,
                      "startColumnIndex": 12, "endColumnIndex": 13},
            "cell": {"userEnteredFormat": {"backgroundColor": rgb(FORMULA_BG)}},
            "fields": "userEnteredFormat.backgroundColor"
        }
    })

    # 4. K・L・M列: 通貨フォーマット（¥#,##0）
    for col in [10, 11, 12]:  # K=10, L=11, M=12
        requests.append({
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 1, "endRowIndex": DATA_ROWS + 1,
                          "startColumnIndex": col, "endColumnIndex": col + 1},
                "cell": {"userEnteredFormat": {
                    "numberFormat": {"type": "CURRENCY", "pattern": "¥#,##0"}
                }},
                "fields": "userEnteredFormat.numberFormat"
            }
        })

    # 5. A列: 年月フォーマット（YYYY-MM）
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 1, "endRowIndex": DATA_ROWS + 1,
                      "startColumnIndex": 0, "endColumnIndex": 1},
            "cell": {"userEnteredFormat": {
                "numberFormat": {"type": "TEXT"}
            }},
            "fields": "userEnteredFormat.numberFormat"
        }
    })

    # 6. B列: 日付フォーマット
    requests.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 1, "endRowIndex": DATA_ROWS + 1,
                      "startColumnIndex": 1, "endColumnIndex": 2},
            "cell": {"userEnteredFormat": {
                "numberFormat": {"type": "DATE", "pattern": "yyyy-mm-dd"}
            }},
            "fields": "userEnteredFormat.numberFormat"
        }
    })

    # 7. ヘッダー行・最初の3列を固定
    requests.append({
        "updateSheetProperties": {
            "properties": {
                "sheetId": sheet_id,
                "gridProperties": {"frozenRowCount": 1, "frozenColumnCount": 3}
            },
            "fields": "gridProperties.frozenRowCount,gridProperties.frozenColumnCount"
        }
    })

    # 8. フィルター設定
    requests.append({
        "setBasicFilter": {
            "filter": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 0,
                    "endRowIndex": DATA_ROWS + 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": 15
                }
            }
        }
    })

    # 9. 列幅最適化
    col_widths = [90, 110, 100, 100, 110, 240, 70, 80, 110, 220, 90, 90, 80, 140, 160]
    for idx, width in enumerate(col_widths):
        requests.append({
            "updateDimensionProperties": {
                "range": {"sheetId": sheet_id, "dimension": "COLUMNS",
                          "startIndex": idx, "endIndex": idx + 1},
                "properties": {"pixelSize": width},
                "fields": "pixelSize"
            }
        })

    # 10. C列: 科目コード データバリデーション（[M1]からのドロップダウン）
    requests.append({
        "setDataValidation": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 1,
                "endRowIndex": DATA_ROWS + 1,
                "startColumnIndex": 2,
                "endColumnIndex": 3
            },
            "rule": {
                "condition": {
                    "type": "ONE_OF_RANGE",
                    "values": [{"userEnteredValue": f"='{M1_SHEET}'!$B$2:$B$86"}]
                },
                "showCustomUi": True,
                "strict": False
            }
        }
    })

    # 11. 条件付き書式: 変幻自在フラグ(I列)が"TRUE"の行をオレンジハイライト
    requests.append({
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": DATA_ROWS + 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": 15
                }],
                "booleanRule": {
                    "condition": {
                        "type": "CUSTOM_FORMULA",
                        "values": [{"userEnteredValue": "=$I2=\"TRUE\""}]
                    },
                    "format": {
                        "backgroundColor": {"red": 1.0, "green": 0.929, "blue": 0.776}
                    }
                }
            },
            "index": 0
        }
    })

    # 12. 条件付き書式: M列差額がマイナスの行を薄赤ハイライト
    requests.append({
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": DATA_ROWS + 1,
                    "startColumnIndex": 12,
                    "endColumnIndex": 13
                }],
                "booleanRule": {
                    "condition": {
                        "type": "NUMBER_LESS",
                        "values": [{"userEnteredValue": "0"}]
                    },
                    "format": {
                        "backgroundColor": {"red": 1.0, "green": 0.800, "blue": 0.800},
                        "textFormat": {"foregroundColor": {"red": 0.8, "green": 0.0, "blue": 0.0}}
                    }
                }
            },
            "index": 1
        }
    })

    ss.batch_update({"requests": requests})
    print("書式設定完了")

    url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit#gid={sheet_id}"
    print(f"\n✅ [P1]PL(発生) 作成完了")
    print(f"URL: {url}")
    print(f"gid: {sheet_id}")
    print(f"展開行数: {DATA_ROWS}行（入力枠）")
    print(f"\n自動補完列(D〜I): 科目コードC入力でVLOOKUP補完")
    print(f"ドロップダウン: C列に[M1]科目マスタ 85科目のプルダウン")
    print(f"条件付き書式: 変幻自在=TRUE行→オレンジ / 差額マイナス→赤")


if __name__ == "__main__":
    main()
