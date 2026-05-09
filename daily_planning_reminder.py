#!/usr/bin/env python3
"""
Daily Planning Reminder — sends a pink-themed self-reminder email each morning.

Setup
-----
1. Generate a Gmail App Password (NOT your regular password):
       https://myaccount.google.com/apppasswords
   (You need 2-Step Verification turned on for App Passwords to be available.)

2. Set environment variables before running:
       export GMAIL_ADDRESS="isabellaxspartz@gmail.com"
       export GMAIL_APP_PASSWORD="plao tiak agik nylh"   # 16-char app password

3. Replace GOOGLE_DOC_ID below with the ID from your daily planning doc URL
   (the long string between /d/ and /edit).

Usage
-----
   python3 daily_planning_reminder.py

Schedule
--------
Run every weekday at 8:00 AM via cron:
   0 8 * * 1-5  /usr/bin/python3 /path/to/daily_planning_reminder.py

Or on macOS via launchd, or via GitHub Actions on a cron schedule.
"""

import os
import smtplib
import ssl
import sys
from datetime import date
from email.message import EmailMessage

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
GMAIL_ADDRESS = os.environ.get("GMAIL_ADDRESS", "isabellaxspartz@gmail.com")
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "plao tiak agik nylh")
RECIPIENT_NAME = "Isabella"

# Replace with the ID from your daily-planning Google Doc URL
GOOGLE_DOC_ID = "1INBSyOPyzwHgB_TeuJaLIATKJ-E1HpJJszIHy02TxYs"
GOOGLE_DOC_URL = f"https://docs.google.com/document/d/{GOOGLE_DOC_ID}/edit"

# Pink theme palette (kept here so it's easy to retune the vibe)
PALETTE = {
    "page_bg":      "#ffeef4",
    "card_bg":      "#fff0f8",
    "card_border":  "#f8c8e4",
    "panel_bg":     "#ffe0f4",
    "text":         "#4d0039",
    "heading":      "#c72d7e",
    "accent":       "#a20055",
    "btn_calendar": "#ff85c1",
    "btn_drive":    "#ff5eaa",
    "btn_slack":    "#e01e5a",
    "btn_todo":     "#c72d7e",
    "btn_doc":      "#ff5eaa",
    "btn_personal": "#a20055",
    "btn_js":       "#ff85c1",
    "btn_law":      "#c72d7e",
}

# ---------------------------------------------------------------------------
# Body builders
# ---------------------------------------------------------------------------
def build_subject(today: date) -> str:
    # Strip leading zero on the day for nicer reading on platforms where %-d works,
    # but keep "%d" for cross-platform safety (Windows doesn't support %-d).
    return f"Daily Planning Reminder \u2014 {today.strftime('%A, %B %d, %Y')}"


def build_plain_text() -> str:
    return f"""
Good morning {RECIPIENT_NAME},

Take 10\u201315 minutes to plan your day.

Top 10 to-dos:
1.
2.
3.
4.
5.
6.
7.
8.
9.
10.

Top 5 priorities:
1.
2.
3.
4.
5.

Useful links:
- Google Calendar: https://calendar.google.com/
- Google Drive: https://drive.google.com/
- Slack: https://slack.com/app
- Microsoft To Do: https://to-do.microsoft.com/
- Daily planning doc: {GOOGLE_DOC_URL}

- Your Future Self
"""


def _list_items(n: int) -> str:
    """Render n empty <li> placeholders for the to-do / priorities lists."""
    line = '          <li style="margin: 10px 0;">__________________________</li>'
    return "\n".join([line] * n)


def build_html() -> str:
    p = PALETTE
    return f"""
<!DOCTYPE html>
<html>
  <body style="font-family: 'Segoe UI', Arial, sans-serif; background: {p['page_bg']}; color: {p['text']}; margin: 0; padding: 24px;">
    <div style="max-width: 640px; margin: 0 auto; background: {p['card_bg']}; border: 1px solid {p['card_border']}; border-radius: 20px; box-shadow: 0 16px 40px rgba(204, 0, 102, 0.12); padding: 24px;">
      <h1 style="margin-top: 0; color: {p['heading']};">Daily Planning Reminder</h1>
      <p style="font-size: 16px; line-height: 1.7;">
        Good morning {RECIPIENT_NAME},
      </p>
      <p style="font-size: 16px; line-height: 1.7;">
        Plan your top 10 tasks for today and choose the 5 priorities that matter most.
      </p>
      <div style="background: {p['panel_bg']}; border-radius: 16px; padding: 18px; margin: 20px 0;">
        <p style="margin: 0 0 12px; font-weight: 600;">Top 10 to-dos</p>
        <ol style="padding-left: 20px; margin: 0; color: {p['text']};">
{_list_items(10)}
        </ol>
      </div>
      <div style="background: {p['panel_bg']}; border-radius: 16px; padding: 18px; margin-bottom: 20px;">
        <p style="margin: 0 0 12px; font-weight: 600;">Top 5 priorities</p>
        <ol style="padding-left: 20px; margin: 0; color: {p['text']};">
{_list_items(5)}
        </ol>
      </div>
      <div style="margin-bottom: 24px;">
        <p style="margin: 0 0 12px; font-weight: 600;">Quick access</p>
        <a href="https://calendar.google.com/" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_calendar']};color:#fff;text-decoration:none;border-radius:10px;">Google Calendar</a>
        <a href="https://drive.google.com/" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_drive']};color:#fff;text-decoration:none;border-radius:10px;">Google Drive</a>
        <a href="https://slack.com/app" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_slack']};color:#fff;text-decoration:none;border-radius:10px;">Slack</a>
        <a href="https://to-do.microsoft.com/" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_todo']};color:#fff;text-decoration:none;border-radius:10px;">Microsoft To Do</a>
        <a href="https://docs.google.com/document/d/1jjW-Q06t-3j7Il-AA4qB0-r8ligqQEkOXbhSmp2nYZw/edit?tab=t.0" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_personal']};color:#fff;text-decoration:none;border-radius:10px;">Personal Statement</a>
        <a href="https://docs.google.com/spreadsheets/d/1kiQ668tEeM42vdMCilsC_MDsZo4hhWxIaiTAqD0jm5M/edit?gid=494249048#gid=494249048" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_js']};color:#fff;text-decoration:none;border-radius:10px;">JS: GTMB</a>
        <a href="https://docs.google.com/spreadsheets/d/1-6Cxp8oooUzkWEg-SR1PB1K8alnrqOvI/edit?rtpof=true&gid=509949564#gid=509949564" style="display:inline-block;margin:4px 6px 4px 0;padding:10px 16px;background:{p['btn_law']};color:#fff;text-decoration:none;border-radius:10px;">Law School List</a>
      </div>
      <p style="margin: 0 0 16px; color: {p['text']};">Open your daily doc template:</p>
      <a href="{GOOGLE_DOC_URL}" style="display:inline-block;margin:4px 0;padding:10px 16px;background:{p['btn_doc']};color:#fff;text-decoration:none;border-radius:10px;">Open Google Doc</a>
      <p style="margin: 24px 0 0; color: {p['accent']};">Make today pretty, productive, and pink \U0001f496</p>
    </div>
  </body>
</html>
"""


# ---------------------------------------------------------------------------
# Send
# ---------------------------------------------------------------------------
def send() -> None:
    if not GMAIL_APP_PASSWORD:
        sys.exit(
            "GMAIL_APP_PASSWORD env var is not set. "
            "Generate one at https://myaccount.google.com/apppasswords"
        )

    today = date.today()
    msg = EmailMessage()
    msg["Subject"] = build_subject(today)
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = GMAIL_ADDRESS
    msg.set_content(build_plain_text())
    msg.add_alternative(build_html(), subtype="html")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.send_message(msg)

    print(f"Sent: {msg['Subject']}")


if __name__ == "__main__":
    send()
