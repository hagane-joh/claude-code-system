"""[P1]のD〜I列とM列のVLOOKUP/差額数式の行参照を正しい行番号に修正する"""
import gspread
from google.oauth2.service_account import Credentials

SCOPES=['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
SPREADSHEET_ID='1wgsziPtMe0sKToFZSZ32vwnmBk4yoAtP-h7MXJNfg2o'
M1="'[M1]科目マスタ'"

def make_vlookup(col_offset, row):
    return f"=IFERROR(IF(C{row}=\"\",\"\",VLOOKUP(C{row},{M1}!$B:$K,{col_offset},FALSE)),\"\")"

def main():
    creds=Credentials.from_service_account_file("credentials/service-account.json",scopes=SCOPES)
    cl=gspread.authorize(creds)
    ss=cl.open_by_key(SPREADSHEET_ID)
    p1=ss.worksheet('[P1]PL(発生)')

    # 現在のシートデータ読み込み（C列のコードを確認）
    print("Reading [P1]...")
    all_rows=p1.get("A1:O620")
    print(f"取得行数: {len(all_rows)}")

    # 行2以降でC列にコードがある行のD〜I, M列を修正
    # バッチで更新するためにリストに溜める
    updates_d=[]  # D col formulas
    updates_e=[]
    updates_f=[]
    updates_g=[]
    updates_h=[]
    updates_i_col=[]
    updates_m=[]

    fixed_count=0
    for idx,row in enumerate(all_rows):
        sheet_row=idx+1
        if sheet_row==1: continue  # ヘッダー
        if len(row)<3 or not row[2].strip(): continue  # C列空はスキップ

        code=row[2].strip()
        # D列: VLOOKUP col 2
        d_expected=make_vlookup(2,sheet_row)
        # E列: VLOOKUP col 3
        e_expected=make_vlookup(3,sheet_row)
        # F列: VLOOKUP col 4
        f_expected=make_vlookup(4,sheet_row)
        # G列: VLOOKUP col 6
        g_expected=make_vlookup(6,sheet_row)
        # H列: VLOOKUP col 7
        h_expected=make_vlookup(7,sheet_row)
        # I列: VLOOKUP col 8
        i_expected=make_vlookup(8,sheet_row)
        # M列: 差額
        m_expected=f"=IF(AND(K{sheet_row}<>\"\",L{sheet_row}<>\"\"),L{sheet_row}-K{sheet_row},\"\")"

        # 現在の値を確認（既に正しければスキップ）
        d_current=row[3] if len(row)>3 else ''
        m_current=row[12] if len(row)>12 else ''

        # 現在のD列がVLOOKUP数式かつ正しい行参照かチェック
        expected_ref=f"C{sheet_row}"
        if d_current and expected_ref in d_current and 'VLOOKUP' in d_current:
            continue  # 既に正しい

        updates_d.append({'range':f"D{sheet_row}","values":[[d_expected]]})
        updates_e.append({'range':f"E{sheet_row}","values":[[e_expected]]})
        updates_f.append({'range':f"F{sheet_row}","values":[[f_expected]]})
        updates_g.append({'range':f"G{sheet_row}","values":[[g_expected]]})
        updates_h.append({'range':f"H{sheet_row}","values":[[h_expected]]})
        updates_i_col.append({'range':f"I{sheet_row}","values":[[i_expected]]})
        updates_m.append({'range':f"M{sheet_row}","values":[[m_expected]]})
        fixed_count+=1

    print(f"修正対象行数: {fixed_count}")
    if fixed_count==0:
        print("修正不要。終了します。")
        return

    # バッチ更新（一度に300セルずつ）
    all_updates=updates_d+updates_e+updates_f+updates_g+updates_h+updates_i_col+updates_m
    print(f"更新セル総数: {len(all_updates)}")

    BATCH=200
    for i in range(0,len(all_updates),BATCH):
        batch=all_updates[i:i+BATCH]
        p1.batch_update(batch,value_input_option="USER_ENTERED")
        print(f"  更新 {i+1}〜{min(i+BATCH,len(all_updates))} / {len(all_updates)}")

    print(f"\n✅ {fixed_count}行のVLOOKUP参照を修正完了")

if __name__=="__main__":
    main()
