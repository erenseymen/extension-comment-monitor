"""Extension discovery and management."""

import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from .browser_profiles import BrowserProfile


@dataclass
class Extension:
    """Represents a browser extension."""
    id: str
    name: str
    version: str
    description: Optional[str] = None
    web_store_url: Optional[str] = None
    profile: Optional[BrowserProfile] = None


class ExtensionDiscoverer:
    """Discovers installed extensions from browser profiles."""
    
    def discover_extensions(self, profile: BrowserProfile) -> List[Extension]:
        """Discover all extensions in a profile."""
        extensions = []
        # Extensions are stored in the profile directory
        extensions_dir = profile.path / 'Extensions'
        
        if not extensions_dir.exists():
            return extensions
        
        # Iterate through extension directories
        for ext_dir in extensions_dir.iterdir():
            if not ext_dir.is_dir():
                continue
            
            # Each extension has version subdirectories
            for version_dir in ext_dir.iterdir():
                if not version_dir.is_dir():
                    continue
                
                manifest_file = version_dir / 'manifest.json'
                if manifest_file.exists():
                    try:
                        with open(manifest_file, 'r', encoding='utf-8') as f:
                            manifest = json.load(f)
                            
                        ext_id = ext_dir.name
                        ext_name = manifest.get('name', ext_id)
                        # Handle localized names
                        if isinstance(ext_name, dict):
                            ext_name = ext_name.get('default_message', ext_id)
                        
                        ext_version = manifest.get('version', '')
                        ext_description = manifest.get('description', '')
                        if isinstance(ext_description, dict):
                            ext_description = ext_description.get('default_message', '')
                        
                        # Construct Chrome Web Store URL
                        web_store_url = f"https://chrome.google.com/webstore/detail/{ext_id}"
                        
                        extension = Extension(
                            id=ext_id,
                            name=ext_name,
                            version=ext_version,
                            description=ext_description,
                            web_store_url=web_store_url,
                            profile=profile
                        )
                        
                        # Only add if not already added (avoid duplicates from multiple versions)
                        if not any(e.id == extension.id for e in extensions):
                            extensions.append(extension)
                    except (json.JSONDecodeError, KeyError, UnicodeDecodeError):
                        continue
        
        return extensions

