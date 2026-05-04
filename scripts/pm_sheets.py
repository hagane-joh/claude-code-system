#!/usr/bin/env python3
"""Shared Google Sheets WBS helper for PM tools."""

import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, date
import re

SHEET_ID = "1NgeZOrHl-pzx0gFljR0xxSBzeqFhTN776Hf-KPXv_ns"
KEY_FILE = "/Users/johhag/.config/gcp/sheets_key.json"
WBS_SHEET = "[全体] WBS"

ACTIVE_STATUSES = {"進行中", "遅延中", "確認待ち", "着手前", "継続中"}
ALERT_STATUSES  = {"遅延中", "確認待ち"}
PROGRESS_STATUSES = {"進行中", "継続中"}

def connect():
    creds = Credentials.from_service_account_file(
        KEY_FILE,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(SHEET_ID)
    return sh

def get_wbs_tasks(sh):
    ws = sh.worksheet(WBS_SHEET)
    rows = ws.get_all_values()
    tasks = []
    for i, row in enumerate(rows):
        if len(row) < 12 or not row[11] or row[11] == "ステータス":
            continue
        task_name = next((row[j] for j in range(6) if row[j].strip()), "")
        if not task_name:
            continue
        # 階層レベルを判定（どの列に値があるか）
        level = next((j for j in range(6) if row[j].strip()), 0)
        tasks.append({
            "row": i + 1,
            "task": task_name.strip(),
            "level": level,
            "note": row[6] if len(row) > 6 else "",
            "notion": row[7] if len(row) > 7 else "",
            "next_check": row[9] if len(row) > 9 else "",
            "deadline": row[10] if len(row) > 10 else "",
            "status": row[11],
            "owner": row[12] if len(row) > 12 else "",
            "person": row[13] if len(row) > 13 else "",
        })
    return tasks

def parse_date(s):
    """Parse M/D or M/DD format to date object."""
    if not s:
        return None
    s = s.strip()
    for fmt in ("%m/%d", "%-m/%-d"):
        try:
            d = datetime.strptime(s, fmt)
            year = date.today().year
            # 年またぎ考慮
            if d.month < date.today().month - 3:
                year += 1
            return date(year, d.month, d.day)
        except ValueError:
            continue
    return None

def days_until(s):
    d = parse_date(s)
    if d is None:
        return None
    return (d - date.today()).days
