# Project: KLMS Skill Set

## Overview
Built a KLMS (Keio Canvas LMS) skill set for the user to manage courses, assignments, announcements, grades, and send Slack reports.

## Key Files & Paths

| Path | Description |
|------|-------------|
| `~/.env` (line 1) | KLMS API token |
| `~/.env` (line 2) | SLACK_WEBHOOK_URL |
| `~/.claude/commands/klms.md` | Skill for fetching courses, assignments, announcements, grades, and sending Slack reports |
| `~/.claude/commands/klms-support.md` | Skill for downloading assignment PDFs via Canvas API and helping with assignments |
| `~/scripts/klms_report.sh` | Standalone script for cron jobs |

## Cron Job
- Runs at **12:00 daily**
- Sends KLMS report to Slack

## API
- **Base URL**: `https://lms.keio.jp/api/v1`
- **Token**: Expires often; regenerate at lms.keio.jp settings page

## Notes
- PDF conversion uses Microsoft Word via AppleScript (`osascript`)
- Output files go to `/tmp/klms_support/` then moved to Desktop
