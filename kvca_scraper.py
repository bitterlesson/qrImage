"""
KVCA Job Board Scraper
Scrapes job postings from the Korea Venture Capital Association job board.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KVCAScraper:
    """Scraper for KVCA job posting board."""

    BASE_URL = "https://www.kvca.or.kr/Program/user_board/list.html"

    def __init__(self):
        """Initialize the scraper with headers to avoid 403 errors."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.kvca.or.kr/',
        })

    def fetch_job_postings(self) -> List[Dict[str, str]]:
        """
        Fetch current job postings from the KVCA board.

        Returns:
            List of dictionaries containing job posting information:
            - id: Unique identifier for the posting
            - title: Job posting title
            - date: Posting date
            - link: URL to the full posting
            - company: Company name (if available)
        """
        try:
            params = {
                'a_gb': 'board',
                'a_cd': '7',
                'a_item': '0',
                'sm': '3_2'
            }

            logger.info(f"Fetching job postings from {self.BASE_URL}")
            response = self.session.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            postings = self._parse_postings(soup)

            logger.info(f"Found {len(postings)} job postings")
            return postings

        except requests.RequestException as e:
            logger.error(f"Error fetching job postings: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return []

    def _parse_postings(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Parse job postings from the HTML soup.

        Args:
            soup: BeautifulSoup object of the page

        Returns:
            List of job posting dictionaries
        """
        postings = []

        # Try to find the table or list containing job postings
        # Common patterns for Korean job boards:
        # - <table> with class containing 'board', 'list', or 'table'
        # - <ul> or <div> with similar classes

        # Method 1: Look for table rows
        table = soup.find('table', class_=lambda x: x and ('board' in x.lower() or 'list' in x.lower()))
        if table:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header row
                posting = self._parse_table_row(row)
                if posting:
                    postings.append(posting)

        # Method 2: Look for list items if no table found
        if not postings:
            list_container = soup.find('ul', class_=lambda x: x and ('board' in x.lower() or 'list' in x.lower()))
            if list_container:
                items = list_container.find_all('li')
                for item in items:
                    posting = self._parse_list_item(item)
                    if posting:
                        postings.append(posting)

        # Method 3: Look for div-based layout
        if not postings:
            board_items = soup.find_all('div', class_=lambda x: x and ('item' in x.lower() or 'post' in x.lower()))
            for item in board_items:
                posting = self._parse_div_item(item)
                if posting:
                    postings.append(posting)

        return postings

    def _parse_table_row(self, row) -> Optional[Dict[str, str]]:
        """Parse a table row into a posting dictionary."""
        try:
            cells = row.find_all('td')
            if len(cells) < 3:
                return None

            # Common structure: [번호, 제목, 작성자, 날짜, 조회수]
            # Extract ID from the first cell (number column)
            post_id = cells[0].get_text(strip=True)

            # Extract title and link
            title_cell = cells[1] if len(cells) > 1 else cells[0]
            link_tag = title_cell.find('a')

            if not link_tag:
                return None

            title = link_tag.get_text(strip=True)
            href = link_tag.get('href', '')

            # Make absolute URL if needed
            if href and not href.startswith('http'):
                href = f"https://www.kvca.or.kr{href}" if href.startswith('/') else f"https://www.kvca.or.kr/{href}"

            # Extract date (usually in one of the last cells)
            date = cells[-2].get_text(strip=True) if len(cells) > 3 else cells[-1].get_text(strip=True)

            # Create unique ID from post number or href
            unique_id = post_id if post_id.isdigit() else href

            return {
                'id': unique_id,
                'title': title,
                'date': date,
                'link': href,
                'company': self._extract_company_from_title(title)
            }
        except Exception as e:
            logger.debug(f"Error parsing table row: {e}")
            return None

    def _parse_list_item(self, item) -> Optional[Dict[str, str]]:
        """Parse a list item into a posting dictionary."""
        try:
            link_tag = item.find('a')
            if not link_tag:
                return None

            title = link_tag.get_text(strip=True)
            href = link_tag.get('href', '')

            if href and not href.startswith('http'):
                href = f"https://www.kvca.or.kr{href}" if href.startswith('/') else f"https://www.kvca.or.kr/{href}"

            # Look for date in spans or divs with class containing 'date'
            date_elem = item.find(class_=lambda x: x and 'date' in x.lower())
            date = date_elem.get_text(strip=True) if date_elem else ""

            return {
                'id': href,
                'title': title,
                'date': date,
                'link': href,
                'company': self._extract_company_from_title(title)
            }
        except Exception as e:
            logger.debug(f"Error parsing list item: {e}")
            return None

    def _parse_div_item(self, item) -> Optional[Dict[str, str]]:
        """Parse a div item into a posting dictionary."""
        try:
            link_tag = item.find('a')
            if not link_tag:
                return None

            title = link_tag.get_text(strip=True)
            href = link_tag.get('href', '')

            if href and not href.startswith('http'):
                href = f"https://www.kvca.or.kr{href}" if href.startswith('/') else f"https://www.kvca.or.kr/{href}"

            # Look for date
            date_elem = item.find(class_=lambda x: x and 'date' in x.lower())
            date = date_elem.get_text(strip=True) if date_elem else ""

            return {
                'id': href,
                'title': title,
                'date': date,
                'link': href,
                'company': self._extract_company_from_title(title)
            }
        except Exception as e:
            logger.debug(f"Error parsing div item: {e}")
            return None

    def _extract_company_from_title(self, title: str) -> str:
        """
        Extract company name from title if present.
        Korean job postings often have format like: [회사명] 직무명
        """
        if '[' in title and ']' in title:
            start = title.index('[')
            end = title.index(']')
            return title[start+1:end].strip()
        elif '(' in title and ')' in title:
            start = title.index('(')
            end = title.index(')')
            return title[start+1:end].strip()
        return ""


if __name__ == "__main__":
    # Test the scraper
    scraper = KVCAScraper()
    postings = scraper.fetch_job_postings()

    if postings:
        print(f"\nFound {len(postings)} job postings:\n")
        for i, posting in enumerate(postings[:5], 1):  # Show first 5
            print(f"{i}. {posting['title']}")
            print(f"   Company: {posting['company']}")
            print(f"   Date: {posting['date']}")
            print(f"   Link: {posting['link']}")
            print()
    else:
        print("No postings found or error occurred")
