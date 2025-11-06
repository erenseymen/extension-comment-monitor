"""Fetch comments from Chrome Web Store."""

import re
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime
import urllib.request
import urllib.parse
from html import unescape


@dataclass
class Comment:
    """Represents a comment from Chrome Web Store."""
    author: str
    text: str
    rating: int
    date: datetime
    extension_id: str
    extension_name: str


class CommentFetcher:
    """Fetches comments from Chrome Web Store extension pages."""
    
    def __init__(self):
        self.user_agent = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    
    def fetch_comments(self, extension_id: str, extension_name: str, 
                      limit: int = 50) -> List[Comment]:
        """Fetch comments for an extension."""
        comments = []
        
        # Chrome Web Store API endpoint for reviews
        # Note: This is a simplified approach. The actual API may require authentication
        # or have rate limits. We'll try to parse the web page.
        url = f"https://chrome.google.com/webstore/detail/{extension_id}/reviews"
        
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', self.user_agent)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                html = response.read().decode('utf-8', errors='ignore')
                
                # Parse comments from the HTML
                # Chrome Web Store embeds review data in JSON-LD or script tags
                comments = self._parse_comments_from_html(html, extension_id, extension_name)
        except Exception as e:
            print(f"Error fetching comments for {extension_id}: {e}")
        
        return comments
    
    def _parse_comments_from_html(self, html: str, extension_id: str, 
                                  extension_name: str) -> List[Comment]:
        """Parse comments from HTML page."""
        comments = []
        
        # Try multiple patterns for embedded JSON data
        # Chrome Web Store embeds data in various script tags
        patterns = [
            r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
            r'AF_initDataCallback\s*\(\s*({.+?})\s*\)',
            r'<script[^>]*type="application/json"[^>]*>(.+?)</script>',
        ]
        
        match = None
        for pattern in patterns:
            match = re.search(pattern, html, re.DOTALL | re.IGNORECASE)
            if match:
                break
        
        if match:
            try:
                json_str = match.group(1)
                # Clean up the JSON string if needed
                json_str = json_str.strip()
                data = json.loads(json_str)
                # Navigate through the data structure to find reviews
                # This structure may vary, so we'll need to adapt
                reviews = self._extract_reviews_from_data(data)
                for review in reviews:
                    comments.append(Comment(
                        author=review.get('author', review.get('userName', 'Unknown')),
                        text=review.get('text', review.get('comment', '')),
                        rating=review.get('rating', review.get('starRating', 0)),
                        date=self._parse_date(review.get('date', review.get('timestamp', ''))),
                        extension_id=extension_id,
                        extension_name=extension_name
                    ))
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                # Silently fail - comment fetching is optional
                pass
        
        # Fallback: try to parse HTML directly
        if not comments:
            comments = self._parse_comments_from_html_fallback(html, extension_id, extension_name)
        
        return comments
    
    def _extract_reviews_from_data(self, data: Dict) -> List[Dict]:
        """Extract reviews from parsed JSON data."""
        reviews = []
        
        # Try common paths in the data structure
        paths = [
            ['reviews', 'reviews'],
            ['reviewData', 'reviews'],
            ['data', 'reviews'],
        ]
        
        for path in paths:
            current = data
            try:
                for key in path:
                    current = current[key]
                if isinstance(current, list):
                    reviews = current
                    break
            except (KeyError, TypeError):
                continue
        
        return reviews
    
    def _parse_comments_from_html_fallback(self, html: str, extension_id: str,
                                           extension_name: str) -> List[Comment]:
        """Fallback method to parse comments from HTML."""
        comments = []
        
        # Look for review elements in HTML
        # This is a simplified approach - actual parsing would need more robust regex/HTML parsing
        review_pattern = r'<div[^>]*class="[^"]*review[^"]*"[^>]*>.*?</div>'
        matches = re.findall(review_pattern, html, re.DOTALL | re.IGNORECASE)
        
        # This is a placeholder - would need proper HTML parsing library
        # For now, return empty list
        return comments
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object."""
        if not date_str:
            return datetime.now()
        
        # Try various date formats
        formats = [
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d',
            '%m/%d/%Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str[:19], fmt)
            except ValueError:
                continue
        
        return datetime.now()

