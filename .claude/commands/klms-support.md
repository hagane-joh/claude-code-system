---
description: KLMS課題のPDF・資料を自動取得してClaude が内容を把握し、回答をサポートする。「課題を手伝って」「klms-support <URL>」「課題サポート」などで起動。
---

KLMS課題の添付資料を自動取得し、内容を把握して回答をサポートします。

## 引数の確認

`$ARGUMENTS` から `https://lms.keio.jp/courses/.../assignments/...` 形式のURLを探す。
URLがなければ「課題ページのURLを教えてください」と聞く。

## Step 1: 課題情報とファイルを一括取得・ダウンロード

以下のBashコマンドを実行する:

```bash
TOKEN=$(head -1 ~/.env)
URL=$(echo "$ARGUMENTS" | grep -oE 'https://lms\.keio\.jp[^ ]+')
COURSE_ID=$(echo "$URL" | grep -oE 'courses/[0-9]+' | grep -oE '[0-9]+')
ASSIGNMENT_ID=$(echo "$URL" | grep -oE 'assignments/[0-9]+' | grep -oE '[0-9]+')

mkdir -p /tmp/klms_support

curl -s -H "Authorization: Bearer $TOKEN" \
  "https://lms.keio.jp/api/v1/courses/$COURSE_ID/assignments/$ASSIGNMENT_ID" \
  | python3 -c "
import json, sys, re, os
import urllib.request

data = json.load(sys.stdin)
token = open(os.path.expanduser('~/.env')).readline().strip()

name = data.get('name', '')
desc_html = data.get('description', '') or ''
desc_text = re.sub(r'<[^>]+>', ' ', desc_html)
desc_text = re.sub(r'\s+', ' ', desc_text).strip()

print('=== 課題情報 ===')
print(f'課題名: {name}')
print(f'締切: {data.get(\"due_at\", \"なし\")}')
print(f'配点: {data.get(\"points_possible\", \"なし\")}点')
print(f'\n=== 説明 ===')
print(desc_text)

# 添付ファイルIDを抽出
file_ids = list(set(re.findall(r'/files/(\d+)', desc_html)))
print(f'\n=== 添付ファイル取得 ===')

downloaded = []
for fid in file_ids:
    try:
        req = urllib.request.Request(
            f'https://lms.keio.jp/api/v1/files/{fid}',
            headers={'Authorization': f'Bearer {token}'}
        )
        with urllib.request.urlopen(req) as r:
            fdata = json.loads(r.read())
        fname = fdata.get('filename', f'file_{fid}')
        dl_url = fdata.get('url', '')
        if dl_url:
            out = f'/tmp/klms_support/{fname}'
            req2 = urllib.request.Request(dl_url, headers={'Authorization': f'Bearer {token}'})
            with urllib.request.urlopen(req2) as r2, open(out, 'wb') as f:
                f.write(r2.read())
            downloaded.append(out)
            print(f'ダウンロード完了: {out}')
    except Exception as e:
        print(f'ファイル {fid} 取得失敗: {e}')

if not downloaded:
    print('添付ファイルなし（説明文のみで進めます）')
"
```

## Step 2: ファイルを読み込む

Step 1でダウンロードされたファイルを Read ツールで読み込む。
- PDFは `pages: "1-20"` を指定して読む
- ファイルがない場合はStep 1の説明文のみで進める

## Step 3: 課題内容を整理して提示

読み込んだ内容をもとに以下を日本語で提示する:

1. **課題の概要** — 何が求められているか1〜2文で要約
2. **設問リスト** — 設問を番号付きで整理
3. **提出形式** — PDFか、何文字程度か、など
4. ユーザーに「どの設問から始めますか？」と聞く

## Step 4: 対話的に回答サポート

設問ごとに以下の流れでサポートする:
- 設問の意図を解説
- 「どう思いますか？」と聞きながら考えを引き出す
- 回答の構成・論点を一緒に整理する（答えを書くのではなくサポート）

追加インプットの受け付け:
- 「文字起こしを貼り付けてください」と案内
- 「別の資料ファイルのパスを教えてください」→ Read ツールで読み込む
- 動画URLが提供された場合は「字幕・キャプションがあれば貼り付けてください」と案内
