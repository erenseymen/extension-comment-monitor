"""Data persistence for profiles and comment history."""

import json
from pathlib import Path
from typing import List, Dict, Optional, Set
from datetime import datetime
from dataclasses import dataclass, asdict
from .browser_profiles import BrowserProfile
from .extensions import Extension
from .comment_fetcher import Comment


@dataclass
class StoredComment:
    """Storable version of Comment."""
    author: str
    text: str
    rating: int
    date: str  # ISO format
    extension_id: str
    extension_name: str


class Storage:
    """Manages application data persistence."""
    
    def __init__(self, config_dir: Optional[Path] = None):
        if config_dir is None:
            config_dir = Path.home() / '.config' / 'extension-comment-monitor'
        self.config_dir = config_dir
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.profiles_file = self.config_dir / 'profiles.json'
        self.comments_file = self.config_dir / 'comments.json'
        self.last_check_file = self.config_dir / 'last_check.json'
    
    def save_selected_profiles(self, profile_paths: List[str]):
        """Save selected profile paths."""
        data = {'profiles': profile_paths}
        with open(self.profiles_file, 'w') as f:
            json.dump(data, f)
    
    def load_selected_profiles(self) -> List[str]:
        """Load selected profile paths."""
        if not self.profiles_file.exists():
            return []
        
        try:
            with open(self.profiles_file, 'r') as f:
                data = json.load(f)
                return data.get('profiles', [])
        except (json.JSONDecodeError, KeyError):
            return []
    
    def save_comments(self, extension_id: str, comments: List[Comment]):
        """Save comments for an extension."""
        if not self.comments_file.exists():
            stored = {}
        else:
            try:
                with open(self.comments_file, 'r') as f:
                    stored = json.load(f)
            except (json.JSONDecodeError):
                stored = {}
        
        # Convert comments to storable format
        stored_comments = []
        for comment in comments:
            stored_comments.append(StoredComment(
                author=comment.author,
                text=comment.text,
                rating=comment.rating,
                date=comment.date.isoformat(),
                extension_id=comment.extension_id,
                extension_name=comment.extension_name
            ))
        
        stored[extension_id] = [asdict(sc) for sc in stored_comments]
        
        with open(self.comments_file, 'w') as f:
            json.dump(stored, f, indent=2)
    
    def load_comments(self, extension_id: str) -> List[Comment]:
        """Load stored comments for an extension."""
        if not self.comments_file.exists():
            return []
        
        try:
            with open(self.comments_file, 'r') as f:
                stored = json.load(f)
                comments_data = stored.get(extension_id, [])
                
                comments = []
                for data in comments_data:
                    comments.append(Comment(
                        author=data['author'],
                        text=data['text'],
                        rating=data['rating'],
                        date=datetime.fromisoformat(data['date']),
                        extension_id=data['extension_id'],
                        extension_name=data['extension_name']
                    ))
                return comments
        except (json.JSONDecodeError, KeyError, ValueError):
            return []
    
    def get_new_comments(self, extension_id: str, new_comments: List[Comment]) -> List[Comment]:
        """Compare new comments with stored ones and return only new ones."""
        stored_comments = self.load_comments(extension_id)
        stored_ids = set()
        
        # Create unique IDs from comment data
        for comment in stored_comments:
            comment_id = f"{comment.author}_{comment.date.isoformat()}_{comment.text[:50]}"
            stored_ids.add(comment_id)
        
        new = []
        for comment in new_comments:
            comment_id = f"{comment.author}_{comment.date.isoformat()}_{comment.text[:50]}"
            if comment_id not in stored_ids:
                new.append(comment)
        
        return new
    
    def update_last_check(self, extension_id: str):
        """Update last check timestamp for an extension."""
        if not self.last_check_file.exists():
            data = {}
        else:
            try:
                with open(self.last_check_file, 'r') as f:
                    data = json.load(f)
            except (json.JSONDecodeError):
                data = {}
        
        data[extension_id] = datetime.now().isoformat()
        
        with open(self.last_check_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def has_updates(self, extension_id: str) -> bool:
        """Check if extension has new comments since last check."""
        # This is a simplified check - in reality, we'd compare timestamps
        # For now, we'll check if there are any stored comments
        comments = self.load_comments(extension_id)
        return len(comments) > 0

