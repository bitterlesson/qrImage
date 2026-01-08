#!/usr/bin/env python3
"""
KVCA Job Posting Notifier
Monitors KVCA job board and sends email notifications for new postings.
"""

import os
import time
import schedule
import logging
from datetime import datetime
from dotenv import load_dotenv

from kvca_scraper import KVCAScraper
from storage import PostingStorage
from email_notifier import EmailNotifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('job_notifier.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class JobNotifierApp:
    """Main application for monitoring and notifying about KVCA job postings."""

    def __init__(self):
        """Initialize the application with configuration from environment variables."""
        # Load environment variables
        load_dotenv()

        # Initialize components
        self.scraper = KVCAScraper()
        self.storage = PostingStorage()

        # Email configuration
        smtp_server = os.getenv('SMTP_SERVER')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')
        self.recipient_email = os.getenv('RECIPIENT_EMAIL')

        # Validate configuration
        if not all([smtp_server, sender_email, sender_password, self.recipient_email]):
            raise ValueError(
                "Missing required environment variables. Please check your .env file.\n"
                "Required: SMTP_SERVER, SENDER_EMAIL, SENDER_PASSWORD, RECIPIENT_EMAIL"
            )

        # Initialize email notifier
        use_tls = os.getenv('USE_TLS', 'true').lower() == 'true'
        self.email_notifier = EmailNotifier(
            smtp_server=smtp_server,
            smtp_port=smtp_port,
            sender_email=sender_email,
            sender_password=sender_password,
            use_tls=use_tls
        )

        # Check interval (in minutes)
        self.check_interval = int(os.getenv('CHECK_INTERVAL_MINUTES', '60'))

        logger.info("Job Notifier App initialized")
        logger.info(f"Check interval: {self.check_interval} minutes")
        logger.info(f"Recipient email: {self.recipient_email}")

    def check_for_new_postings(self):
        """Check for new job postings and send notifications if found."""
        try:
            logger.info("=" * 60)
            logger.info(f"Starting check at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            # Fetch current postings
            current_postings = self.scraper.fetch_job_postings()

            if not current_postings:
                logger.warning("No postings fetched - site might be down or blocking requests")
                return

            # Check for new postings
            new_postings = self.storage.get_new_postings(current_postings)

            if new_postings:
                logger.info(f"Found {len(new_postings)} new job posting(s)!")

                # Log new postings
                for posting in new_postings:
                    logger.info(f"  - {posting['title']}")

                # Send email notification
                success = self.email_notifier.send_notification(
                    self.recipient_email,
                    new_postings
                )

                if success:
                    logger.info(f"Email notification sent successfully to {self.recipient_email}")
                else:
                    logger.error("Failed to send email notification")
            else:
                logger.info("No new postings found")

            logger.info(f"Check completed. Total postings on board: {len(current_postings)}")

        except Exception as e:
            logger.error(f"Error during check: {e}", exc_info=True)

    def test_email_connection(self) -> bool:
        """Test the email connection before starting the scheduler."""
        logger.info("Testing email connection...")
        if self.email_notifier.test_connection():
            logger.info("✓ Email connection test successful")
            return True
        else:
            logger.error("✗ Email connection test failed")
            return False

    def run_once(self):
        """Run a single check (useful for testing)."""
        logger.info("Running single check...")
        self.check_for_new_postings()
        logger.info("Single check completed")

    def run_scheduled(self):
        """Run the notifier on a schedule."""
        logger.info("=" * 60)
        logger.info("KVCA Job Posting Notifier Started")
        logger.info("=" * 60)

        # Test email connection first
        if not self.test_email_connection():
            logger.error("Email connection test failed. Please check your email configuration.")
            logger.error("The notifier will still run, but email notifications may not work.")

        # Run initial check
        logger.info("\nRunning initial check...")
        self.check_for_new_postings()

        # Schedule periodic checks
        logger.info(f"\nScheduling checks every {self.check_interval} minutes...")
        schedule.every(self.check_interval).minutes.do(self.check_for_new_postings)

        logger.info("Scheduler started. Press Ctrl+C to stop.")
        logger.info("=" * 60)

        # Run scheduler
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n" + "=" * 60)
            logger.info("Notifier stopped by user")
            logger.info("=" * 60)


def main():
    """Main entry point for the application."""
    import sys

    # Parse command line arguments
    run_once = '--once' in sys.argv or '-o' in sys.argv
    test_email = '--test-email' in sys.argv

    try:
        app = JobNotifierApp()

        if test_email:
            # Test email connection only
            app.test_email_connection()
        elif run_once:
            # Run a single check
            app.run_once()
        else:
            # Run on schedule
            app.run_scheduled()

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
