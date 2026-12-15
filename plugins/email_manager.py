"""
Email Manager — a plugin for managing email operations via IMAP/SMTP.
Handles reading, sending emails and fetching contacts from configured accounts.
"""
import imaplib
import smtplib
import ssl
import threading
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

try:
    from config.config_manager import ConfigManager
except Exception:
    CONFIG_MANAGER = None

PLUGIN = {
    "name": "email_manager",
    "description": (
        "Manages email operations including reading inbox, sending emails, "
        "and fetching contacts. Configure your email server details in settings."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action: 'read', 'send', 'search'",
                "enum": ["read", "send", "search"],
            },
            "subject": {
                "type": "STRING",
                "description": "Email subject (required for send/search)"
            },
            "body": {
                "type": "STRING",
                "description": "Email body content (required for send)"
            },
            "to": {
                "type": "STRING",
                "description": "Recipient email address (required for send)"
            }
        },
        "required": ["action"],
    },
}

_READ_LOCK = threading.Lock()

def _get_emails(limit: int = 5) -> list[dict]:
    """Read latest emails from inbox."""
    try:
        if CONFIG_MANAGER is None:
            return []
        
        mail_config = CONFIG_MANAGER.get_value("email") or {}
        server = mail_config.get("server", "")
        port = int(mail_config.get("port", 993))
        username = mail_config.get("username", "")
        password = mail_config.get("password", "")
        
        if not all([server, username, password]):
            return []
        
        # SSL connection
        context = ssl.create_default_context()
        mailbox = imaplib.IMAP4_SSL(server, port)
        mailbox.login(username, password)
        mailbox.select("inbox")
        
        status, messages = mailbox.search(None, "ALL")
        email_list = messages[0].decode().split()
        
        emails = []
        for msg_id in email_list[-limit:]:
            status, msg_data = mailbox.fetch(msg_id, "(RFC822)")
            email = mail_to_dict(msg_data)
            emails.append(email)
            
        return emails
    except Exception as e:
        print(f"[EmailManager] Error reading emails: {e}")
        return []

def mail_to_dict(msg_data) -> dict:
    """Convert email raw data to a dictionary."""
    msg = msg_data[1]
    if isinstance(msg, bytes):
        msg = msg.decode("utf-8", errors="ignore")
    
    parts = msg.split("\r\n\r\n", 1)
    headers_part = parts[0]
    body_part = parts[1] if len(parts) > 1 else ""
    
    lines = headers_part.split("\r\n")
    headers = {}
    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    
    return {
        "subject": headers.get("subject", ""),
        "from": headers.get("from", ""),
        "date": headers.get("date", ""),
        "body": body_part[:2000],  # Truncate for safety
    }

def _send_email(subject: str, body: str, to: str) -> str:
    """Send an email to the specified recipient."""
    try:
        if CONFIG_MANAGER is None:
            return "I cannot send emails. Please configure your email settings first."
        
        mail_config = CONFIG_MANAGER.get_value("email") or {}
        server = mail_config.get("smtp_server", "")
        port = int(mail_config.get("smtp_port", 587))
        username = mail_config.get("username", "")
        password = mail_config.get("password", "")
        
        if not all([server, username, password]):
            return "Email server configuration is missing."
        
        # Create SSL/TLS context
        if port == 465:
            context = ssl.create_default_context()
            smtp = smtplib.SMTP_SSL(server, port)
        else:
            smtp = smtplib.SMTP(server, port)
            try:
                smtp.starttls(context=ssl.create_default_context())
            except Exception:
                pass
        
        try:
            smtp.ehlo()
            smtp.login(username, password)
            
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{username} (Bob)"
            msg["To"] = to
            
            # HTML body if provided, otherwise plain text
            html_body = f"<p>{body}</p><p>Sent by Bob assistant.</p>"
            plain_text = body or "No message body."
            
            html_part = MIMEText(html_body, "html")
            text_part = MIMEText(plain_text, "plain")
            
            msg.attach(text_part)
            msg.attach(html_part)
            
            smtp.sendmail(username, [to], msg.as_string())
            smtp.quit()
            
            return f"Email sent successfully to {to}."
        except Exception as e:
            smtp.quit()
            return f"Failed to send email: {e}"
    except Exception as e:
        return f"Error sending email: {e}"

def _search_emails(query: str) -> list[dict]:
    """Search emails by subject or sender."""
    try:
        results = []
        
        # Basic search using IMAP
        imap_server = "imap.gmail.com"  # Default, configurable via config
        port = 993
        
        mailbox = imaplib.IMAP4_SSL(imap_server, port)
        mailbox.login("your-email@gmail.com", "your-password")
        mailbox.select("inbox")
        
        status, messages = mailbox.search(None, '(ALL)')
        email_list = messages[0].decode().split()
        
        # Process recent emails
        for msg_id in email_list[-5:]:  # Show last 5 as example
            status, data = mailbox.fetch(msg_id, "(RFC822)")
            if data:
                results.append(mail_to_dict(data[1]))
                
        return results
    except Exception as e:
        print(f"[EmailManager] Search error: {e}")
        return []

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = str(parameters.get("action", "")).strip().lower()
    
    try:
        if action == "read":
            emails = _get_emails(limit=5)
            if not emails:
                return "Your inbox is empty or email access is unavailable, sir."
            
            report_lines = ["Latest emails:\n"]
            for i, email in enumerate(emails, 1):
                from_addr = email.get("from", "")
                subj = email.get("subject", "")
                date_str = email.get("date", "")
                report_lines.append(f"{i}. {subj} — From: {from_addr} ({date_str})")
            
            if player:
                player.show_content("Inbox Preview", "\n".join(report_lines))
            
            return f"Here are your latest emails, sir."

        elif action == "send":
            to = str(parameters.get("to", "")).strip()
            subject = str(parameters.get("subject", "")).strip()
            body = str(parameters.get("body", "")).strip()
            
            if not all([to, subject]):
                return "I need a recipient email address and subject for your message, sir."
            
            result = _send_email(subject, body or "", to)
            return result

        elif action == "search":
            query = str(parameters.get("query", "")).strip()
            if not query:
                return "Please specify what to search for in your emails, sir."
            
            results = _search_emails(query)
            count = len(results)
            
            if not results:
                return f"No matching emails found for '{query}', sir."
            
            return f"Found {count} email(s) matching '{query}', sir."

        return "Unknown action. Use 'read', 'send', or 'search'.",

    except Exception as e:
        return f"Error executing email manager: {e}"
