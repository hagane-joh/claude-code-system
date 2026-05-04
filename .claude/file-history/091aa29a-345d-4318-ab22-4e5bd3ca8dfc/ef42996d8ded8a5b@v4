#!/usr/bin/env python3
"""KLMS sync: downloads new Files and Pages from all course modules into ~/KLMS/"""

import os, json, hashlib, re, sys, html, datetime
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

TOKEN = open(os.path.expanduser("~/.env")).readline().strip()
BASE = "https://lms.keio.jp/api/v1"
KLMS_DIR = Path.home() / "KLMS"
LOG_FILE = Path.home() / ".klms_sync.log"

HEADERS = {"Authorization": f"Bearer {TOKEN}"}

def api_get(path, params=None):
    qs = "&".join(params or []) + "&per_page=100"
    url = f"{BASE}{path}?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code}: {path}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  Error {path}: {e}", file=sys.stderr)
        return None

def fetch_file_meta(file_id):
    meta = api_get(f"/files/{file_id}")
    if not meta or "url" not in meta:
        return None
    return meta.get("filename", f"file_{file_id}"), meta["url"]

def safe_name(name):
    return re.sub(r'[/:<>|?*"\\]', '_', name).strip()

def md5_bytes(data):
    return hashlib.md5(data).hexdigest()

def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def build_existing_md5s(folder):
    result = set()
    if not folder.exists():
        return result
    for p in folder.rglob("*"):
        if p.is_file() and not p.name.startswith("."):
            try:
                result.add(md5_file(p))
            except Exception:
                pass
    return result

def normalize_course_name(full_name):
    m = re.search(r'[\u3000](.+)$', full_name)
    if m:
        return m.group(1).strip()
    parts = full_name.rsplit(' ', 1)
    return parts[-1] if len(parts) > 1 else full_name

def find_klms_folder(normalized):
    def norm(s):
        return s.replace('ａ','a').replace('ｂ','b').replace('Ⅱ','II').replace('Ⅰ','I')

    existing = [d for d in KLMS_DIR.iterdir() if d.is_dir()]
    n_norm = norm(normalized)

    for d in existing:
        if norm(d.name) == n_norm:
            return d
    subject = n_norm.split('[')[0].strip()
    for d in existing:
        if norm(d.name).startswith(subject) or subject in norm(d.name):
            return d

    new_dir = KLMS_DIR / safe_name(normalized)
    new_dir.mkdir(parents=True, exist_ok=True)
    return new_dir

def page_to_markdown(page_data):
    """Convert Canvas page HTML body to plain markdown-ish text."""
    body = page_data.get("body") or ""
    # Strip HTML tags, unescape entities
    text = re.sub(r'<br\s*/?>', '\n', body)
    text = re.sub(r'<[^>]+>', '', text)
    text = html.unescape(text)
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    title = page_data.get("title", "")
    updated = (page_data.get("updated_at") or "")[:10]
    return f"# {title}\n更新: {updated}\n\n{text}"

def sync_files(course_id, course_norm, course_dir, modules, existing_md5s, log_lines):
    total_new = 0
    total_skipped = 0
    for module in modules:
        module_name = safe_name(module["name"])
        module_dir = course_dir / module_name
        items = module.get("items", [])
        file_items = [i for i in items if i.get("type") == "File"]
        if not file_items:
            continue
        module_dir.mkdir(parents=True, exist_ok=True)
        for item in file_items:
            file_id = item.get("content_id")
            if not file_id:
                continue
            result = fetch_file_meta(file_id)
            if not result:
                continue
            filename, dl_url = result
            dest = module_dir / filename
            if dest.exists():
                total_skipped += 1
                continue
            try:
                with urllib.request.urlopen(urllib.request.Request(dl_url), timeout=60) as r:
                    data = r.read()
            except Exception as e:
                print(f"  DL失敗: {filename}: {e}", file=sys.stderr)
                continue
            h = md5_bytes(data)
            if h in existing_md5s:
                total_skipped += 1
                continue
            dest.write_bytes(data)
            existing_md5s.add(h)
            total_new += 1
            msg = f"  [FILE] {course_norm}/{module_name}/{filename}"
            print(msg)
            log_lines.append(msg)
    return total_new, total_skipped

def sync_pages(course_id, course_norm, course_dir, modules, existing_md5s, log_lines):
    """Save Page items from modules as .md files."""
    total_new = 0
    total_skipped = 0
    for module in modules:
        module_name = safe_name(module["name"])
        module_dir = course_dir / module_name
        items = module.get("items", [])
        page_items = [i for i in items if i.get("type") == "Page"]
        if not page_items:
            continue
        module_dir.mkdir(parents=True, exist_ok=True)
        for item in page_items:
            page_url = item.get("page_url") or item.get("url")
            if not page_url:
                continue
            page_data = api_get(f"/courses/{course_id}/pages/{urllib.parse.quote(page_url, safe='')}")
            if not page_data or isinstance(page_data, dict) and "errors" in page_data:
                continue
            title = page_data.get("title", page_url)
            filename = safe_name(title) + ".md"
            dest = module_dir / filename
            content = page_to_markdown(page_data)
            data = content.encode("utf-8")
            h = md5_bytes(data)
            if dest.exists():
                # Update only if content changed
                existing_h = md5_file(dest)
                if existing_h == h:
                    total_skipped += 1
                    continue
            if h in existing_md5s and dest.exists():
                total_skipped += 1
                continue
            dest.write_bytes(data)
            existing_md5s.add(h)
            total_new += 1
            msg = f"  [PAGE] {course_norm}/{module_name}/{filename}"
            print(msg)
            log_lines.append(msg)
    return total_new, total_skipped

def main():
    courses = api_get("/courses", ["enrollment_state=active"])
    if not courses or isinstance(courses, dict):
        print("コース取得失敗")
        sys.exit(1)

    total_new = 0
    total_skipped = 0
    log_lines = []

    for course in courses:
        course_id = course["id"]
        course_full = course["name"]
        course_norm = normalize_course_name(course_full)
        course_dir = find_klms_folder(course_norm)

        print(f"\n{course_norm}")

        modules = api_get(f"/courses/{course_id}/modules", ["include[]=items"])
        if not modules or isinstance(modules, dict):
            continue

        existing_md5s = build_existing_md5s(course_dir)

        fn, fs = sync_files(course_id, course_norm, course_dir, modules, existing_md5s, log_lines)
        pn, ps = sync_pages(course_id, course_norm, course_dir, modules, existing_md5s, log_lines)
        total_new += fn + pn
        total_skipped += fs + ps

    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    summary = f"[{ts}] 新規{total_new}件(ファイル+ページ), スキップ{total_skipped}件"
    print(f"\n{summary}")

    with open(LOG_FILE, "a") as f:
        f.write(summary + "\n")
        for l in log_lines:
            f.write(l + "\n")

    if total_new > 0:
        try:
            webhook = None
            for line in open(os.path.expanduser("~/.env")):
                if line.startswith("SLACK_WEBHOOK_URL="):
                    webhook = line.strip().split("=", 1)[1]
            if webhook:
                blocks = [
                    {"type": "header", "text": {"type": "plain_text", "text": ":books: KLMS 新着資料", "emoji": True}},
                    {"type": "section", "text": {"type": "mrkdwn", "text": f"*{total_new}件* の新しいファイル/ページを取得しました\n" + "\n".join(log_lines[:10])}},
                ]
                payload = json.dumps({"blocks": blocks}).encode()
                req = urllib.request.Request(webhook, data=payload, headers={"Content-Type": "application/json"})
                urllib.request.urlopen(req, timeout=10)
                print("Slack通知送信")
        except Exception as e:
            print(f"Slack通知失敗: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
