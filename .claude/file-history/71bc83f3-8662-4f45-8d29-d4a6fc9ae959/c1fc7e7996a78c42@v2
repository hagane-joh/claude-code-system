"""旧PL(発生) → [P1]PL(発生) データ移行スクリプト"""
import gspread
from google.oauth2.service_account import Credentials
import calendar, re

SCOPES = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID = '1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
M1 = "'[M1]科目マスタ'"

# 旧シート行番号 → (科目コード, 支出内容ラベル, チャネル, 財務会計照合グループ, 備考)
# 行178(フルフィルメント費合計)は行180+181の内訳で代替するため除外
TARGET_ROWS = {
    117: ("B-001", "国内EC売上原価(実績)", "EC-JP", "売上原価",       "【移行】旧PL(発生)より。チャネル別分解は別途確認"),
    180: ("F-001", "フルフィルメント費/倉庫保管料",              "EC-JP", "発送配達費",    "【移行】旧PL(発生)より"),
    181: ("F-002", "フルフィルメント費/フルフィルメント管理費(HYP)", "EC-JP", "発送配達費", "【移行】旧PL(発生)より"),
    224: ("E2-009", "変幻支援費/その他",                         "都度",  "事業成長支援費","【移行】旧PL(発生)より。E2科目への内訳分解が必要"),
    227: ("E3-001", "販促費/撮影費",                             "HQ",   "撮影費",        "【移行】旧PL(発生)より"),
    228: ("E3-004", "販促費/寄付金・スポンサー",                 "HQ",   "寄付金",        "【移行】旧PL(発生)より"),
    229: ("G-001",  "システム費/ECシステム運用費",               "EC-JP", "管理諸費",      "【移行】旧PL(発生)より。G-001/G-002分解は別途確認"),
    231: ("I-001",  "管理費/役員報酬(比企)",                     "HQ",   "役員報酬",      "【移行】旧PL(発生)より"),
    232: ("I-004",  "管理費/旅費交通費",                         "HQ",   "旅費交通費",    "【移行】旧PL(発生)より"),
    233: ("I-005",  "管理費/通信費",                             "HQ",   "通信交通費",    "【移行】旧PL(発生)より"),
    234: ("I-006",  "管理費/地代家賃",                           "HQ",   "地代家賃",      "【移行】旧PL(発生)より"),
    235: ("I-014",  "管理費/雑費",                               "HQ",   "雑費",          "【移行】旧PL(発生)より"),
    236: ("I-013",  "管理費/租税公課",                           "HQ",   "租税公課",      "【移行】旧PL(発生)より"),
    237: ("I-015",  "管理費/会計事務所費用(加藤)",               "HQ",   "管理諸費",      "【移行】旧PL(発生)より"),
}

def parse_yen(s):
    s = str(s).replace('¥','').replace(',','').strip()
    try: return int(float(s))
    except: return None

def last_day(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    return f"{ym}-{calendar.monthrange(y, m)[1]:02d}"

def main():
    creds = Credentials.from_service_account_file("credentials/service-account.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SPREADSHEET_ID)

    # 旧シート読み込み
    old_ws = ss.worksheet('PL（発生）')
    old_rows = old_ws.get_all_values()

    # 月次列マッピング (row3, index=2)
    header = old_rows[2]
    month_cols = {}
    for i, h in enumerate(header):
        if re.match(r'\d{4}/\d{2}/\d{2}', h.strip()):
            parts = h.strip().split('/')
            month_cols[i] = f"{parts[0]}-{parts[1].zfill(2)}"

    # 移行データ生成
    records = []
    for row_num, (code, label, ch, fa_grp, note) in sorted(TARGET_ROWS.items()):
        src_row = old_rows[row_num - 1]
        for col_idx, ym in sorted(month_cols.items()):
            v = parse_yen(src_row[col_idx]) if col_idx < len(src_row) else None
            if v is None or v == 0:
                continue
            r_sheet = len(records) + 2  # 書き込み先シートの行番号
            records.append([
                ym,          # A: 年月
                last_day(ym),# B: 日付（月末）
                code,        # C: 科目コード
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,2,FALSE)),\"\")",  # D
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,3,FALSE)),\"\")",  # E
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,4,FALSE)),\"\")",  # F
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,6,FALSE)),\"\")",  # G
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,7,FALSE)),\"\")",  # H
                f"=IFERROR(IF(C{r_sheet}=\"\",\"\",VLOOKUP(C{r_sheet},{M1}!$B:$K,8,FALSE)),\"\")",  # I
                label,       # J: 支出内容
                "",          # K: 予測額
                v,           # L: 実績額
                f"=IF(AND(K{r_sheet}<>\"\",L{r_sheet}<>\"\"),L{r_sheet}-K{r_sheet},\"\")",  # M
                fa_grp,      # N: 財務会計照合グループ
                note,        # O: 備考
            ])

    # 年月・科目コード順にソート
    records.sort(key=lambda r: (r[0], r[2]))

    print(f"移行レコード数: {len(records)}")

    # [P1]PL(発生) に書き込み
    p1_ws = ss.worksheet('[P1]PL(発生)')
    end_row = len(records) + 1
    p1_ws.update(
        range_name=f"A2:O{end_row}",
        values=records,
        value_input_option="USER_ENTERED"
    )

    # 期別サマリー
    from collections import Counter
    periods = Counter()
    for r in records:
        ym = r[0]
        y, m = int(ym[:4]), int(ym[5:7])
        if m >= 10: fy = y + 1
        else: fy = y
        if fy == 2024: periods['R5期(2023-10〜2024-09)'] += 1
        elif fy == 2025: periods['R6期(2024-10〜2025-09)'] += 1
        elif fy == 2026: periods['R7期(2025-10〜2026-09)'] += 1
        else: periods[f'その他({ym[:4]})'] += 1

    print("\n=== 期別レコード数 ===")
    for k, v in sorted(periods.items()):
        print(f"  {k}: {v}行")

    print("\n=== 科目別レコード数 ===")
    code_cnt = Counter(r[2] for r in records)
    for code, cnt in sorted(code_cnt.items()):
        label = TARGET_ROWS.get(next(k for k,v in TARGET_ROWS.items() if v[0]==code), (code,"?","","",""))[1]
        print(f"  {code} {label}: {cnt}行")

    print(f"\n✅ 移行完了: {len(records)}行を[P1]PL(発生)に書き込み")

if __name__ == "__main__":
    main()
