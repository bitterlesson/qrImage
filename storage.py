"""
Storage Module
Manages persistence of seen job postings to detect new ones.
"""

import json
import os
from typing import List, Dict, Set
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PostingStorage:
    """Manages storage of seen job postings."""

    def __init__(self, storage_file: str = "seen_postings.json"):
        """
        Initialize storage.

        Args:
            storage_file: Path to JSON file for storing seen posting IDs
        """
        self.storage_file = storage_file
        self._ensure_storage_exists()

    def _ensure_storage_exists(self):
        """Create storage file if it doesn't exist."""
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'seen_ids': [],
                    'last_check': None,
                    'postings_history': []
                }, f, ensure_ascii=False, indent=2)
            logger.info(f"Created new storage file: {self.storage_file}")

    def load_seen_postings(self) -> Set[str]:
        """
        Load the set of previously seen posting IDs.

        Returns:
            Set of posting IDs that have been seen before
        """
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('seen_ids', []))
        except Exception as e:
            logger.error(f"Error loading seen postings: {e}")
            return set()

    def save_seen_postings(self, posting_ids: Set[str]):
        """
        Save the set of seen posting IDs.

        Args:
            posting_ids: Set of posting IDs to save
        """
        try:
            # Load existing data
            data = self._load_storage_data()

            # Update seen IDs
            data['seen_ids'] = list(posting_ids)
            data['last_check'] = datetime.now().isoformat()

            # Write back to file
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Saved {len(posting_ids)} posting IDs to storage")
        except Exception as e:
            logger.error(f"Error saving seen postings: {e}")

    def _load_storage_data(self) -> Dict:
        """Load all storage data."""
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading storage data: {e}")
            return {
                'seen_ids': [],
                'last_check': None,
                'postings_history': []
            }

    def add_postings_to_history(self, postings: List[Dict[str, str]]):
        """
        Add new postings to the history for record keeping.

        Args:
            postings: List of posting dictionaries to add to history
        """
        try:
            data = self._load_storage_data()

            # Add timestamp to each posting
            timestamp = datetime.now().isoformat()
            for posting in postings:
                history_entry = {
                    'discovered_at': timestamp,
                    **posting
                }
                data['postings_history'].append(history_entry)

            # Keep only last 100 postings in history to prevent file from growing too large
            data['postings_history'] = data['postings_history'][-100:]

            # Write back to file
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Added {len(postings)} postings to history")
        except Exception as e:
            logger.error(f"Error adding postings to history: {e}")

    def get_new_postings(self, current_postings: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Identify which postings are new compared to previously seen ones.

        Args:
            current_postings: List of current job postings

        Returns:
            List of new postings that haven't been seen before
        """
        seen_ids = self.load_seen_postings()

        # Filter for new postings
        new_postings = [
            posting for posting in current_postings
            if posting['id'] not in seen_ids
        ]

        # Update seen IDs with current postings
        current_ids = {posting['id'] for posting in current_postings}
        updated_seen_ids = seen_ids.union(current_ids)

        # Save updated IDs
        self.save_seen_postings(updated_seen_ids)

        # Add new postings to history
        if new_postings:
            self.add_postings_to_history(new_postings)

        return new_postings

    def get_last_check_time(self) -> str:
        """
        Get the timestamp of the last check.

        Returns:
            ISO format timestamp string or "Never" if never checked
        """
        data = self._load_storage_data()
        last_check = data.get('last_check')
        return last_check if last_check else "Never"

    def clear_storage(self):
        """Clear all stored data (use with caution)."""
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump({
                'seen_ids': [],
                'last_check': None,
                'postings_history': []
            }, f, ensure_ascii=False, indent=2)
        logger.info("Storage cleared")


if __name__ == "__main__":
    # Test the storage module
    storage = PostingStorage("test_seen_postings.json")

    # Simulate some postings
    test_postings = [
        {'id': '1', 'title': 'Test Job 1', 'date': '2024-01-01', 'link': 'http://test1.com', 'company': 'Company A'},
        {'id': '2', 'title': 'Test Job 2', 'date': '2024-01-02', 'link': 'http://test2.com', 'company': 'Company B'},
    ]

    print("First check - should find 2 new postings:")
    new_postings = storage.get_new_postings(test_postings)
    print(f"Found {len(new_postings)} new postings")

    print("\nSecond check with same postings - should find 0 new postings:")
    new_postings = storage.get_new_postings(test_postings)
    print(f"Found {len(new_postings)} new postings")

    print("\nThird check with one new posting - should find 1 new posting:")
    test_postings.append({'id': '3', 'title': 'Test Job 3', 'date': '2024-01-03', 'link': 'http://test3.com', 'company': 'Company C'})
    new_postings = storage.get_new_postings(test_postings)
    print(f"Found {len(new_postings)} new postings")

    print(f"\nLast check time: {storage.get_last_check_time()}")

    # Clean up test file
    if os.path.exists("test_seen_postings.json"):
        os.remove("test_seen_postings.json")
        print("\nTest file cleaned up")
