"""
Email Notification Module
Sends email notifications for new job postings.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailNotifier:
    """Handles sending email notifications."""

    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str,
                 sender_password: str, use_tls: bool = True):
        """
        Initialize email notifier.

        Args:
            smtp_server: SMTP server address (e.g., 'smtp.gmail.com')
            smtp_port: SMTP server port (e.g., 587 for TLS, 465 for SSL)
            sender_email: Email address to send from
            sender_password: Password or app-specific password for sender email
            use_tls: Whether to use TLS encryption (recommended)
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.use_tls = use_tls

    def send_notification(self, recipient_email: str, postings: List[Dict[str, str]]) -> bool:
        """
        Send email notification about new job postings.

        Args:
            recipient_email: Email address to send notification to
            postings: List of new job posting dictionaries

        Returns:
            True if email was sent successfully, False otherwise
        """
        if not postings:
            logger.info("No postings to notify about")
            return True

        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🔔 KVCA 신규 채용공고 {len(postings)}건"
            msg['From'] = self.sender_email
            msg['To'] = recipient_email

            # Create email body
            text_body = self._create_text_body(postings)
            html_body = self._create_html_body(postings)

            # Attach both plain text and HTML versions
            part1 = MIMEText(text_body, 'plain', 'utf-8')
            part2 = MIMEText(html_body, 'html', 'utf-8')

            msg.attach(part1)
            msg.attach(part2)

            # Send email
            self._send_email(msg, recipient_email)

            logger.info(f"Successfully sent notification email to {recipient_email}")
            return True

        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
            return False

    def _create_text_body(self, postings: List[Dict[str, str]]) -> str:
        """Create plain text email body."""
        body = f"KVCA 채용게시판에 신규 공고 {len(postings)}건이 등록되었습니다.\n\n"
        body += "=" * 60 + "\n\n"

        for i, posting in enumerate(postings, 1):
            body += f"{i}. {posting['title']}\n"
            if posting.get('company'):
                body += f"   회사: {posting['company']}\n"
            if posting.get('date'):
                body += f"   등록일: {posting['date']}\n"
            body += f"   링크: {posting['link']}\n\n"

        body += "=" * 60 + "\n"
        body += "KVCA 채용게시판: https://www.kvca.or.kr/Program/user_board/list.html?a_gb=board&a_cd=7&a_item=0&sm=3_2\n"

        return body

    def _create_html_body(self, postings: List[Dict[str, str]]) -> str:
        """Create HTML email body."""
        html = """
        <html>
        <head>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans KR', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .header h1 {
                    margin: 0;
                    font-size: 24px;
                }
                .content {
                    background: #f9f9f9;
                    padding: 20px;
                    border-radius: 0 0 10px 10px;
                }
                .posting {
                    background: white;
                    margin: 15px 0;
                    padding: 20px;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .posting-title {
                    font-size: 18px;
                    font-weight: bold;
                    color: #2d3748;
                    margin-bottom: 10px;
                }
                .posting-meta {
                    color: #718096;
                    font-size: 14px;
                    margin: 5px 0;
                }
                .posting-link {
                    display: inline-block;
                    margin-top: 10px;
                    padding: 8px 16px;
                    background: #667eea;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    font-size: 14px;
                }
                .posting-link:hover {
                    background: #5568d3;
                }
                .footer {
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #e2e8f0;
                    color: #718096;
                    font-size: 14px;
                }
                .footer a {
                    color: #667eea;
                    text-decoration: none;
                }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔔 KVCA 신규 채용공고</h1>
                <p style="margin: 10px 0 0 0; font-size: 16px;">""" + f"{len(postings)}건의 새로운 공고가 등록되었습니다" + """</p>
            </div>
            <div class="content">
        """

        for i, posting in enumerate(postings, 1):
            html += f"""
                <div class="posting">
                    <div class="posting-title">{i}. {posting['title']}</div>
            """

            if posting.get('company'):
                html += f'<div class="posting-meta">🏢 회사: {posting["company"]}</div>'

            if posting.get('date'):
                html += f'<div class="posting-meta">📅 등록일: {posting["date"]}</div>'

            html += f"""
                    <a href="{posting['link']}" class="posting-link">공고 보기 →</a>
                </div>
            """

        html += """
            </div>
            <div class="footer">
                <p>이 알림은 KVCA 채용게시판 모니터링 서비스에서 발송되었습니다.</p>
                <p><a href="https://www.kvca.or.kr/Program/user_board/list.html?a_gb=board&a_cd=7&a_item=0&sm=3_2">KVCA 채용게시판 바로가기</a></p>
            </div>
        </body>
        </html>
        """

        return html

    def _send_email(self, msg: MIMEMultipart, recipient_email: str):
        """Send the email message via SMTP."""
        if self.use_tls:
            # Use TLS (recommended for most providers)
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
        else:
            # Use SSL
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=30) as server:
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

    def test_connection(self) -> bool:
        """
        Test the SMTP connection and credentials.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            if self.use_tls:
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.sender_email, self.sender_password)
            else:
                with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=30) as server:
                    server.login(self.sender_email, self.sender_password)

            logger.info("SMTP connection test successful")
            return True
        except Exception as e:
            logger.error(f"SMTP connection test failed: {e}")
            return False


if __name__ == "__main__":
    # This is a test - you need to provide your actual email credentials
    print("Email Notifier Module")
    print("\nTo test this module, you need to:")
    print("1. Set up email credentials in a .env file")
    print("2. Run the main application")
    print("\nExample .env configuration:")
    print("SMTP_SERVER=smtp.gmail.com")
    print("SMTP_PORT=587")
    print("SENDER_EMAIL=your-email@gmail.com")
    print("SENDER_PASSWORD=your-app-specific-password")
    print("RECIPIENT_EMAIL=your-email@gmail.com")
