"""Browser profile detection and management."""

import os
import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class BrowserProfile:
    """Represents a browser profile."""
    name: str
    path: Path
    browser_type: str  # 'chrome' or 'brave'


class BrowserProfileDetector:
    """Detects Chromium-based browser profiles."""
    
    # Common browser profile locations
    BROWSER_PATHS = {
        'chrome': [
            Path.home() / '.config' / 'google-chrome',
            Path.home() / '.config' / 'chromium',
        ],
        'brave': [
            Path.home() / '.config' / 'BraveSoftware' / 'Brave-Browser',
        ],
    }
    
    def detect_profiles(self) -> List[BrowserProfile]:
        """Detect all available browser profiles."""
        profiles = []
        
        for browser_type, base_paths in self.BROWSER_PATHS.items():
            for base_path in base_paths:
                if not base_path.exists():
                    continue
                
                # Look for profile directories
                for item in base_path.iterdir():
                    if item.is_dir():
                        # Check if it's a profile directory
                        # Profiles are usually named "Default", "Profile 1", etc.
                        # or have a "Preferences" file
                        prefs_file = item / 'Preferences'
                        if prefs_file.exists():
                            profile_name = self._get_profile_name(item, browser_type)
                            profiles.append(BrowserProfile(
                                name=profile_name,
                                path=item,
                                browser_type=browser_type
                            ))
        
        return profiles
    
    def _get_profile_name(self, profile_path: Path, browser_type: str) -> str:
        """Extract profile name from path or preferences."""
        # Try to read name from Preferences
        prefs_file = profile_path / 'Preferences'
        if prefs_file.exists():
            try:
                with open(prefs_file, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                    account_info = prefs.get('account_info', [])
                    if account_info:
                        name = account_info[0].get('given_name', '')
                        if name:
                            return f"{browser_type.title()} - {name}"
            except (json.JSONDecodeError, KeyError, IndexError):
                pass
        
        # Fallback to directory name
        dir_name = profile_path.name
        if dir_name == 'Default':
            return f"{browser_type.title()} - Default"
        else:
            return f"{browser_type.title()} - {dir_name}"

