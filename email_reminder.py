"""Email reminder automation for Work Tracker."""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date, datetime, timedelta
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from storage import WorkTrackerStorage
from config import get_config


def get_work_day_info(target_date: date) -> dict:
    """Get work day information (Mon-Fri only)."""
    day_name = target_date.strftime("%A")
    is_weekend = target_date.weekday() >= 5
    
    if target_date.weekday() == 4:  # Friday
        next_work_day = target_date + timedelta(days=3)
    elif target_date.weekday() == 5:  # Saturday
        next_work_day = target_date + timedelta(days=2)
    elif target_date.weekday() == 6:  # Sunday
        next_work_day = target_date + timedelta(days=1)
    else:
        next_work_day = target_date + timedelta(days=1)
    
    return {
        'date': target_date,
        'date_str': target_date.strftime("%Y-%m-%d"),
        'day_name': day_name,
        'is_weekend': is_weekend,
        'next_work_day': next_work_day,
        'next_work_day_str': next_work_day.strftime("%Y-%m-%d"),
        'next_work_day_name': next_work_day.strftime("%A"),
    }


def check_today_entries(storage: WorkTrackerStorage) -> tuple:
    """Check if user has logged work for today."""
    today = date.today()
    today_str = today.strftime("%Y-%m-%d")
    entries = storage.get_entries_for_period(today_str, today_str)
    return len(entries) > 0, len(entries), today


def send_reminder_email(
    to_email: str,
    subject: str,
    body: str,
    smtp_server: str = "smtp.gmail.com",
    smtp_port: int = 587,
    sender_email: str = None,
    sender_password: str = None
) -> bool:
    """Send reminder email via SMTP."""
    if not sender_email or not sender_password:
        print("Email credentials not configured. Set SENDER_EMAIL and SENDER_PASSWORD environment variables.")
        return False
    
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'html'))
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        print(f"Reminder email sent to {to_email}")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def generate_reminder_body(today_info: dict, has_entry: bool, entry_count: int) -> str:
    """Generate email body for reminder."""
    if has_entry:
        status = f"✅ You've logged {entry_count} entr{'y' if entry_count == 1 else 'ies'} today"
        action = "Great job! You can still add more if needed."
    else:
        status = "⚠️ No work logged yet today"
        action = "Please take a moment to log your work."
    
    next_day = today_info['next_work_day']
    
    return f"""
    <html>
    <body style="font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #2F5496 0%, #1e3a5f 100%); color: white; padding: 30px; border-radius: 12px 12px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 24px;">📋 Work Tracker Reminder</h1>
            <p style="margin: 10px 0 0; opacity: 0.9;">Daily work logging reminder</p>
        </div>
        
        <div style="background: #fafbfc; border: 1px solid #d1d5db; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <div style="background: {'#dcfce7' if has_entry else '#fef2f2'}; border: 1px solid {'#bbf7d0' if has_entry else '#fecaca'}; border-radius: 8px; padding: 20px; margin-bottom: 24px;">
                <h2 style="margin: 0 0 8px; color: {'#15803d' if has_entry else '#dc2626'}; font-size: 18px;">{status}</h2>
                <p style="margin: 0; color: {'#166534' if has_entry else '#991b1b'};">{action}</p>
            </div>
            
            <div style="background: white; border: 1px solid #d1d5db; border-radius: 8px; padding: 20px; margin-bottom: 24px;">
                <h3 style="margin: 0 0 12px; color: #374151; font-size: 16px;">📅 Today's Info</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; color: #6b7280;">Date</td>
                        <td style="padding: 8px 0; font-weight: 600; text-align: right;">{today_info['day_name']}, {today_info['date_str']}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #6b7280;">Next Work Day</td>
                        <td style="padding: 8px 0; font-weight: 600; text-align: right;">{today_info['next_work_day_name']} ({today_info['next_work_day_str']})</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #6b7280;">Work Week</td>
                        <td style="padding: 8px 0; font-weight: 600; text-align: right;">Monday - Friday</td>
                    </tr>
                </table>
            </div>
            
            <div style="text-align: center; margin-top: 24px;">
                <a href="http://localhost:8501" style="background: #2F5496; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600; display: inline-block;">
                    Open Work Tracker
                </a>
                <p style="margin: 16px 0 0; font-size: 12px; color: #6b7280;">Or run: <code>streamlit run streamlit_app.py</code></p>
            </div>
            
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 24px 0;">
            <p style="font-size: 12px; color: #9ca3af; text-align: center; margin: 0;">
                This is an automated reminder from your Work Tracker.<br>
                Sent at {datetime.now().strftime('%H:%M')} on {today_info['day_name']}
            </p>
        </div>
    </body>
    </html>
    """


def run_reminder_check():
    """Main function to check and send reminder."""
    # Configuration - set via environment variables
    to_email = os.environ.get("REMINDER_EMAIL", "niranjana.k@incture.com")
    sender_email = os.environ.get("SENDER_EMAIL")
    sender_password = os.environ.get("SENDER_PASSWORD")
    smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    
    print(f"Running reminder check at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target email: {to_email}")
    
    # Skip weekends
    today = date.today()
    if today.weekday() >= 5:
        print("Today is weekend, skipping reminder.")
        return
    
    # Initialize storage
    storage = WorkTrackerStorage()
    
    # Check today's entries
    has_entry, entry_count, _ = check_today_entries(storage)
    today_info = get_work_day_info(today)
    
    print(f"Today: {today_info['day_name']} ({today_info['date_str']})")
    print(f"Has entry: {has_entry} ({entry_count} entries)")
    
    # Generate email
    subject = f"Work Tracker Reminder - {today_info['day_name']} {today_info['date_str']}"
    body = generate_reminder_body(today_info, has_entry, entry_count)
    
    # Send email if configured
    if sender_email and sender_password:
        send_reminder_email(
            to_email=to_email,
            subject=subject,
            body=body,
            smtp_server=smtp_server,
            smtp_port=smtp_port,
            sender_email=sender_email,
            sender_password=sender_password
        )
    else:
        print("Email not sent - credentials not configured.")
        print("Set SENDER_EMAIL and SENDER_PASSWORD environment variables to enable.")
        print("\n--- Email Preview ---")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print("Body (HTML):")
        print(body[:500] + "...")


if __name__ == "__main__":
    run_reminder_check()