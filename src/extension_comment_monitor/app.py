"""Main GTK application."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, GLib, Gio
from typing import List, Dict, Optional, Callable

from .browser_profiles import BrowserProfileDetector, BrowserProfile
from .extensions import ExtensionDiscoverer, Extension
from .comment_fetcher import CommentFetcher, Comment
from .storage import Storage


class ProfileSelectionWindow(Adw.Window):
    """First-run window for selecting browser profiles."""
    
    def __init__(self, profiles: List[BrowserProfile], on_selected=None):
        super().__init__()
        self.profiles = profiles
        self.on_selected = on_selected
        self.selected_profiles = []
        
        self.set_title("Select Browser Profiles")
        self.set_default_size(600, 400)
        
        # Header
        header = Adw.HeaderBar()
        
        # Content
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_margin_top(20)
        box.set_margin_bottom(20)
        box.set_margin_start(20)
        box.set_margin_end(20)
        
        # Title
        title = Gtk.Label(label="Select Browser Profiles")
        title.add_css_class("title-1")
        box.append(title)
        
        # Description
        desc = Gtk.Label(label="Choose which browser profiles to monitor for extension comments.")
        desc.add_css_class("body")
        desc.set_wrap(True)
        box.append(desc)
        
        # Profile list
        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.MULTIPLE)
        self.list_box.add_css_class("boxed-list")
        
        for profile in profiles:
            row = Adw.ActionRow()
            row.set_title(profile.name)
            row.set_subtitle(str(profile.path))
            
            switch = Gtk.Switch()
            switch.set_active(False)
            switch.connect("notify::active", self._on_switch_toggled, profile)
            row.add_suffix(switch)
            row.set_activatable_widget(switch)
            
            self.list_box.append(row)
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self.list_box)
        scrolled.set_vexpand(True)
        box.append(scrolled)
        
        # Continue button
        self.continue_btn = Gtk.Button(label="Continue")
        self.continue_btn.add_css_class("suggested-action")
        self.continue_btn.connect("clicked", self._on_continue)
        self.continue_btn.set_sensitive(False)
        box.append(self.continue_btn)
        
        # Set content
        self.set_content(box)
    
    def _on_switch_toggled(self, switch, active, profile):
        if switch.get_active():
            if profile not in self.selected_profiles:
                self.selected_profiles.append(profile)
        else:
            if profile in self.selected_profiles:
                self.selected_profiles.remove(profile)
        
        self.continue_btn.set_sensitive(len(self.selected_profiles) > 0)
    
    def _on_continue(self, button):
        if self.on_selected:
            self.on_selected(self.selected_profiles)
        self.close()


class MainWindow(Adw.ApplicationWindow):
    """Main application window with RSS reader-like interface."""
    
    def __init__(self, app, selected_profiles: List[BrowserProfile], storage: Storage):
        super().__init__(application=app)
        self.selected_profiles = selected_profiles
        self.storage = storage
        self.extensions: List[Extension] = []
        self.comments: Dict[str, List[Comment]] = {}
        self.show_updated_only = False
        
        self.set_title("Extension Comment Monitor")
        self.set_default_size(1000, 700)
        
        # Header
        header = Adw.HeaderBar()
        
        # Refresh button
        refresh_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        refresh_btn.connect("clicked", self._on_refresh)
        header.pack_start(refresh_btn)
        
        # Filter toggle
        self.filter_btn = Gtk.ToggleButton(label="Show Updated Only")
        self.filter_btn.connect("toggled", self._on_filter_toggled)
        header.pack_end(self.filter_btn)
        
        # Main layout: sidebar + content
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_position(300)
        
        # Left sidebar: Extension list
        self.sidebar = self._create_sidebar()
        paned.set_start_child(self.sidebar)
        
        # Right content: Comment feed
        self.content = self._create_content()
        paned.set_end_child(self.content)
        
        # Main box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        main_box.append(header)
        main_box.append(paned)
        
        self.set_content(main_box)
        
        # Load data
        self._load_extensions()
        self._refresh_comments()
    
    def _create_sidebar(self) -> Gtk.Widget:
        """Create the extension list sidebar."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        
        # Title
        title = Gtk.Label(label="Extensions")
        title.add_css_class("title-4")
        title.set_margin_top(12)
        title.set_margin_bottom(12)
        title.set_margin_start(12)
        title.set_margin_end(12)
        box.append(title)
        
        # Extension list
        self.extension_list = Gtk.ListBox()
        self.extension_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.extension_list.connect("row-activated", self._on_extension_selected)
        self.extension_list.add_css_class("boxed-list")
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self.extension_list)
        scrolled.set_vexpand(True)
        box.append(scrolled)
        
        return box
    
    def _create_content(self) -> Gtk.Widget:
        """Create the comment feed content area."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        
        # Title
        self.content_title = Gtk.Label(label="Select an extension to view comments")
        self.content_title.add_css_class("title-2")
        self.content_title.set_margin_top(12)
        self.content_title.set_margin_bottom(12)
        self.content_title.set_margin_start(12)
        self.content_title.set_margin_end(12)
        box.append(self.content_title)
        
        # Comment list
        self.comment_list = Gtk.ListBox()
        self.comment_list.add_css_class("boxed-list")
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self.comment_list)
        scrolled.set_vexpand(True)
        box.append(scrolled)
        
        return box
    
    def _load_extensions(self):
        """Load extensions from selected profiles."""
        discoverer = ExtensionDiscoverer()
        self.extensions = []
        
        for profile in self.selected_profiles:
            extensions = discoverer.discover_extensions(profile)
            self.extensions.extend(extensions)
        
        self._update_extension_list()
    
    def _update_extension_list(self):
        """Update the extension list in sidebar."""
        # Clear existing
        while self.extension_list.get_first_child():
            self.extension_list.remove(self.extension_list.get_first_child())
        
        # Filter extensions if needed
        extensions_to_show = self.extensions
        if self.show_updated_only:
            extensions_to_show = [
                ext for ext in self.extensions
                if self.storage.has_updates(ext.id)
            ]
        
        # Add extensions
        for extension in extensions_to_show:
            row = Adw.ActionRow()
            row.set_title(extension.name)
            row.set_subtitle(extension.id)
            
            # Add update indicator
            if self.storage.has_updates(extension.id):
                indicator = Gtk.Label(label="●")
                indicator.add_css_class("accent")
                row.add_suffix(indicator)
            
            self.extension_list.append(row)
    
    def _refresh_comments(self):
        """Refresh comments for all extensions."""
        fetcher = CommentFetcher()
        
        for extension in self.extensions:
            comments = fetcher.fetch_comments(extension.id, extension.name)
            new_comments = self.storage.get_new_comments(extension.id, comments)
            
            if new_comments:
                self.comments[extension.id] = comments
                self.storage.save_comments(extension.id, comments)
                self.storage.update_last_check(extension.id)
        
        self._update_extension_list()
    
    def _on_refresh(self, button):
        """Handle refresh button click."""
        self._refresh_comments()
    
    def _on_filter_toggled(self, button):
        """Handle filter toggle."""
        self.show_updated_only = button.get_active()
        self._update_extension_list()
    
    def _on_extension_selected(self, list_box, row):
        """Handle extension selection."""
        index = row.get_index()
        extensions_to_show = self.extensions
        if self.show_updated_only:
            extensions_to_show = [
                ext for ext in self.extensions
                if self.storage.has_updates(ext.id)
            ]
        
        if 0 <= index < len(extensions_to_show):
            extension = extensions_to_show[index]
            self._show_extension_comments(extension)
    
    def _show_extension_comments(self, extension: Extension):
        """Display comments for selected extension."""
        # Update title
        self.content_title.set_label(f"Comments: {extension.name}")
        
        # Clear existing comments
        while self.comment_list.get_first_child():
            self.comment_list.remove(self.comment_list.get_first_child())
        
        # Load comments
        comments = self.storage.load_comments(extension.id)
        
        if not comments:
            no_comments = Gtk.Label(label="No comments found for this extension.")
            no_comments.add_css_class("body")
            no_comments.set_margin_top(20)
            no_comments.set_margin_bottom(20)
            self.comment_list.append(no_comments)
        else:
            for comment in comments:
                row = self._create_comment_row(comment)
                self.comment_list.append(row)
    
    def _create_comment_row(self, comment: Comment) -> Gtk.Widget:
        """Create a row widget for a comment."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_margin_start(12)
        box.set_margin_end(12)
        
        # Author and date
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        
        author_label = Gtk.Label(label=comment.author)
        author_label.add_css_class("heading")
        author_label.set_halign(Gtk.Align.START)
        header_box.append(author_label)
        
        date_label = Gtk.Label(label=comment.date.strftime("%Y-%m-%d %H:%M"))
        date_label.add_css_class("caption")
        date_label.set_halign(Gtk.Align.END)
        date_label.set_hexpand(True)
        header_box.append(date_label)
        
        box.append(header_box)
        
        # Rating
        if comment.rating > 0:
            rating_label = Gtk.Label(label="★" * comment.rating)
            rating_label.add_css_class("caption")
            rating_label.set_halign(Gtk.Align.START)
            box.append(rating_label)
        
        # Comment text
        text_label = Gtk.Label(label=comment.text)
        text_label.add_css_class("body")
        text_label.set_wrap(True)
        text_label.set_halign(Gtk.Align.START)
        text_label.set_selectable(True)
        box.append(text_label)
        
        return box


class ExtensionCommentMonitorApp(Adw.Application):
    """Main application class."""
    
    def __init__(self):
        super().__init__(application_id="com.github.extensioncommentmonitor",
                        flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.storage = Storage()
        self.selected_profiles = []
    
    def do_activate(self):
        """Activate the application."""
        # Check if profiles are already selected
        selected_paths = self.storage.load_selected_profiles()
        
        if not selected_paths:
            # First run - show profile selection
            detector = BrowserProfileDetector()
            profiles = detector.detect_profiles()
            
            if not profiles:
                # No profiles found - show error
                self._show_error("No browser profiles found")
                return
            
            # Show profile selection window
            window = ProfileSelectionWindow(profiles, self._on_profiles_selected)
            window.present()
        else:
            # Load profiles from stored paths
            from pathlib import Path
            for path_str in selected_paths:
                path = Path(path_str)
                if path.exists():
                    # Determine browser type from path
                    browser_type = 'chrome'
                    if 'Brave' in str(path):
                        browser_type = 'brave'
                    
                    profile = BrowserProfile(
                        name=path.name,
                        path=path,
                        browser_type=browser_type
                    )
                    self.selected_profiles.append(profile)
            
            if self.selected_profiles:
                window = MainWindow(self, self.selected_profiles, self.storage)
                window.present()
            else:
                # Profiles no longer exist - reset
                self.storage.save_selected_profiles([])
                self.do_activate()  # Retry
    
    def _on_profiles_selected(self, profiles: List[BrowserProfile]):
        """Handle profile selection."""
        self.selected_profiles = profiles
        
        # Save selected profiles
        profile_paths = [str(p.path) for p in profiles]
        self.storage.save_selected_profiles(profile_paths)
        
        # Show main window
        window = MainWindow(self, profiles, self.storage)
        window.present()
    
    def _show_error(self, message: str):
        """Show an error dialog."""
        dialog = Adw.MessageDialog(
            heading="Error",
            body=message
        )
        dialog.add_response("ok", "OK")
        dialog.connect("response", lambda d, r: d.close())
        dialog.present()


def main():
    """Application entry point."""
    app = ExtensionCommentMonitorApp()
    app.run()


if __name__ == "__main__":
    main()

