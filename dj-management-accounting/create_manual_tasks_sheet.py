"""[運用]手作業リスト シート作成 — 羽金さん・比企さんへの引き継ぎ用"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'

NAV   ={"red":0.122,"green":0.161,"blue":0.216}
WHITE ={"red":1.0,  "green":1.0,  "blue":1.0}
RED   ={"red":1.0,  "green":0.800,"blue":0.800}
ORANGE={"red":1.0,  "green":0.929,"blue":0.776}
YELLOW={"red":1.0,  "green":0.976,"blue":0.820}
GREEN ={"red":0.851,"green":0.965,"blue":0.851}
GRAY  ={"red":0.937,"green":0.937,"blue":0.937}
TEAL  ={"red":0.184,"green":0.502,"blue":0.502}

def rgb(c): return {"red":c["red"],"green":c["green"],"blue":c["blue"]}

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)

    name='[運用]手作業リスト'
    existing=[ws.title for ws in ss.worksheets()]
    if name in existing: ss.del_worksheet(ss.worksheet(name))
    ws=ss.add_worksheet(title=name,rows=60,cols=7)
    sid=ws.id

    # ====== タスク定義 ======
    # (優先度, カテゴリ, タスク名, 担当, 対象シート, 詳細, 期限目安)
    # 優先度: 🔴最高 / 🟠高 / 🟡中 / 🟢低
    TASKS=[
        # ─── 🔴 M&A成立に直結 ───
        ("🔴","財務照合","支払手数料(G2)データの移行",
         "比企","[P1]PL(発生)",
         "財務会計「支払手数料」¥7,124,891/年が[P1]に未入力。"
         "G2-001(Shopify手数料)・G2-002(決済手数料)を月次で入力。"
         "[Raw]Amex・[calc]Amex シートから抽出可能。",
         "最優先"),
        ("🔴","財務照合","変幻支援費(E2-008)の月次入力",
         "比企","[P1]PL(発生)",
         "成長支援フィー¥300,000/月がP1に未入力（P2には入っている）。"
         "2025-06〜の全月分をP1にも入力する必要あり。"
         "E2-008で入力。支出内容に「変幻自在」と明記。",
         "最優先"),
        ("🔴","財務照合","[R1]予実照合 財務会計金額(D列)の入力",
         "比企・加藤","[R1]予実照合",
         "加藤さんの試算表から月次の財務会計実績金額をD列に転記する。"
         "売上・変幻支援費・支払手数料の3項目は完全一致が必要。",
         "毎月月末"),
        ("🔴","売上原価","[R3]売上原価検算 B/S由来売上原価(H列)の入力",
         "加藤","[R3]売上原価検算",
         "財務会計の月次売上原価額をH列に手入力。"
         "これで管理会計計算原価との差異率を自動確認できる。",
         "毎月"),

        # ─── 🟠 EBITDA精度向上に必要 ───
        ("🟠","EBITDA","減価償却費(I-016)の月次入力",
         "加藤・比企","[P1]PL(発生)",
         "年¥677,096の減価償却費を月次（¥56,425/月）でI-016コードで入力。"
         "EBITDA計算の精度に直接影響する。",
         "次回月次"),
        ("🟠","EBITDA","売上原価(B-001)の精度確認",
         "比企・加藤","[P1]PL(発生)",
         "旧PL行117から移行した値で現在は入力済み。"
         "しかしMatrixifyのLine:Variant Costと最大¥3.7M/月の乖離あり。"
         "正確な月次売上原価は加藤さんの試算表の値で上書き確認が必要。",
         "次回月次"),
        ("🟠","EBITDA","広告費の内訳分解(E1-001/E1-002/E1-003)",
         "比企","[P1]PL(発生)",
         "現在E1-001(Meta国内)のみ移行済み。"
         "E1-002(Google広告)とE1-003(Meta海外)が未分解。"
         "変幻自在の請求書から国内/海外を分けて入力。"
         "E1-003は正常化EBITDA加算戻し対象のため重要。",
         "次回月次"),
        ("🟠","EBITDA","変幻支援費の詳細分解(E2-001〜E2-007)",
         "比企","[P1]PL(発生)",
         "現在E2-008(成長支援フィー)とE2-009(その他)のみ移行。"
         "変幻自在の請求書②を確認してE2-001〜E2-007に分解入力。"
         "E2-006(ショールーム)・E2-004(WWD)も正常化対象。",
         "次回月次"),

        # ─── 🟡 月次運用・継続作業 ───
        ("🟡","月次運用","2026-05以降の月次データ入力",
         "比企","[P1][P2]",
         "2026-05〜の売上・費用データは現在ゼロ。"
         "[運用]月次フローシートのStep 01〜12に沿って毎月入力する。",
         "毎月月初15日まで"),
        ("🟡","月次運用","フルフィルメント費(F)の2026-03〜月次確認",
         "比企","[P1]PL(発生)",
         "2026-03以降のF-001〜F-004が未入力。"
         "HYP・ECMSジャパンの請求書から毎月入力。",
         "毎月"),
        ("🟡","月次運用","B1買い手提示シートの±変幻支援費フィー分入力",
         "羽金","[B1]買い手提示",
         "「委託額−代替コスト」の正常化調整額を手動で入力。"
         "変幻自在にかかるコストを内製化した場合のコスト試算が必要。"
         "M&A交渉時の重要パラメータ。",
         "M&A本格化前"),
        ("🟡","データ品質","棚卸資産(D-001〜D-005)の月次入力",
         "比企・加藤","[P1]PL(発生)",
         "期首棚卸・期末棚卸・前払金が未入力。"
         "[R3]売上原価検算の3者照合を機能させるために必要。"
         "在庫数量×仕入単価で月末算出。",
         "毎月月初"),

        # ─── 🟢 確認・整備事項 ───
        ("🟢","データ品質","R5期(2023-10〜2024-09)・R6期売上データの確認",
         "比企","[P1]PL(発生)",
         "売上(A科目)はR7期(2025-10〜)のみ移行済み。"
         "R5/R6の売上データは旧PL行41〜97を参照して追加移行が必要。"
         "step14_sales_adv.pyは旧PL全期間分を移行済みなので確認のみ。",
         "M&A資料作成前"),
        ("🟢","データ品質","M&A関連費用(K-004)の入力",
         "羽金","[P1]PL(発生)",
         "FA費用・デューデリジェンス費用等をK-004で入力。"
         "正常化EBITDA計算で加算戻しされる一過性費用。",
         "発生時"),
        ("🟢","契約確認","地代家賃の変動理由の確認",
         "羽金・比企","—",
         "月次で変動が見られる地代家賃(I-006)の契約形態を確認。"
         "買い手からの質問に答えられるよう整理する。",
         "M&A本格化前"),
        ("🟢","契約確認","加藤税理士への前払金処理方法の確認",
         "羽金","—",
         "発注済み未納品の前払金の現在の会計処理を確認。"
         "[R3]売上原価検算のD-004・D-005の入力基準に影響する。",
         "次回MTG"),
    ]

    # ====== シート書き込み ======
    title_row=[["DAUGHTERS JEWELRY — 手作業・判断が必要なタスク一覧","","","","","",""]]
    ws.update(range_name="A1:G1",values=title_row)

    hdr=[["優先度","カテゴリ","タスク名","担当","対象シート","詳細・手順","期限目安"]]
    ws.update(range_name="A2:G2",values=hdr)

    data=[]
    for t in TASKS:
        data.append(list(t))
    ws.update(range_name=f"A3:G{2+len(data)}",values=data)

    # ====== フォーマット ======
    reqs=[]
    TOTAL=2+len(data)

    # タイトル
    reqs.append({"mergeCells":{"range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,"startColumnIndex":0,"endColumnIndex":7},"mergeType":"MERGE_ALL"}})
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":0,"endRowIndex":1,"startColumnIndex":0,"endColumnIndex":7},
        "cell":{"userEnteredFormat":{"backgroundColor":rgb(NAV),"textFormat":{"foregroundColor":rgb(WHITE),"bold":True,"fontSize":12},"horizontalAlignment":"CENTER"}},
        "fields":"userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"}})

    # ヘッダー
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":2,"startColumnIndex":0,"endColumnIndex":7},
        "cell":{"userEnteredFormat":{"backgroundColor":rgb(TEAL),"textFormat":{"foregroundColor":rgb(WHITE),"bold":True},"horizontalAlignment":"CENTER"}},
        "fields":"userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"}})

    # 優先度別の行背景色
    PRIORITY_COLORS={"🔴":RED,"🟠":ORANGE,"🟡":YELLOW,"🟢":GREEN}
    for i,t in enumerate(data):
        r0=2+i
        color=PRIORITY_COLORS.get(t[0],GRAY)
        reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":r0,"endRowIndex":r0+1,"startColumnIndex":0,"endColumnIndex":2},
            "cell":{"userEnteredFormat":{"backgroundColor":rgb(color)}},
            "fields":"userEnteredFormat.backgroundColor"}})

    # 詳細列(F)を折り返し
    reqs.append({"repeatCell":{"range":{"sheetId":sid,"startRowIndex":2,"endRowIndex":TOTAL,"startColumnIndex":5,"endColumnIndex":6},
        "cell":{"userEnteredFormat":{"wrapStrategy":"WRAP"}},
        "fields":"userEnteredFormat.wrapStrategy"}})

    # 列幅
    col_widths=[80,100,200,80,120,320,100]
    for i,w in enumerate(col_widths):
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"COLUMNS","startIndex":i,"endIndex":i+1},"properties":{"pixelSize":w},"fields":"pixelSize"}})

    # 行高
    for i in range(len(data)):
        reqs.append({"updateDimensionProperties":{"range":{"sheetId":sid,"dimension":"ROWS","startIndex":2+i,"endIndex":3+i},"properties":{"pixelSize":70},"fields":"pixelSize"}})

    # フリーズ
    reqs.append({"updateSheetProperties":{"properties":{"sheetId":sid,"gridProperties":{"frozenRowCount":2}},"fields":"gridProperties.frozenRowCount"}})

    # フィルター
    reqs.append({"setBasicFilter":{"filter":{"range":{"sheetId":sid,"startRowIndex":1,"endRowIndex":TOTAL,"startColumnIndex":0,"endColumnIndex":7}}}})

    ss.batch_update({"requests":reqs})
    print(f"✅ {name} 作成完了 (gid={sid})")
    print(f"  タスク数: {len(data)}")

    # コンソールにも出力
    print("\n" + "="*70)
    print("手作業・判断が必要なタスク一覧")
    print("="*70)
    for t in data:
        print(f"\n{t[0]} [{t[1]}] {t[2]}")
        print(f"  担当: {t[3]} / 対象: {t[4]}")
        print(f"  期限: {t[6]}")

if __name__=="__main__":
    main()
