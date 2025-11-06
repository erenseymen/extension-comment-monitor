# Development Tasks

## Project: Extension Comment Monitor - GTK App

### Task List

- [x] Set up project structure with GTK4, Python, and Flatpak configuration
- [x] Implement browser profile detection (Chrome, Brave) in home directory
- [x] Implement extension discovery from browser profiles
- [x] Implement Chrome Web Store comment fetching functionality
- [x] Create first-run profile selection UI
- [x] Create RSS reader-like main UI with extension list and comment feed
- [x] Implement filtering to show only updated feeds
- [x] Add data persistence for selected profiles and comment history
- [x] Create Flatpak manifest and packaging files

---

## Progress Log

### 2025-01-XX - Initial Implementation
- ✅ Created project structure with proper Python package layout
- ✅ Set up GTK4/Adwaita application skeleton
- ✅ Implemented `BrowserProfileDetector` class to find Chrome and Brave profiles
  - Searches in `~/.config/google-chrome`, `~/.config/chromium`, and `~/.config/BraveSoftware/Brave-Browser`
  - Detects profiles by checking for `Preferences` file
  - Extracts profile names from preferences or directory names
- ✅ Implemented `ExtensionDiscoverer` class
  - Reads extension manifests from profile `Extensions` directory
  - Handles localized extension names and descriptions
  - Constructs Chrome Web Store URLs
- ✅ Implemented `CommentFetcher` class
  - Fetches comments from Chrome Web Store pages
  - Parses embedded JSON data from HTML
  - Handles multiple JSON embedding patterns
  - Note: Chrome Web Store doesn't have a public API, so this uses web scraping
- ✅ Created `ProfileSelectionWindow` for first-run experience
  - Shows all detected profiles with switches
  - Allows multiple profile selection
  - Saves selected profiles to storage
- ✅ Created `MainWindow` with RSS reader-like interface
  - Left sidebar: Extension list with update indicators
  - Right panel: Comment feed for selected extension
  - Refresh button to fetch latest comments
  - Filter toggle: "Show Updated Only" to filter extensions with new comments
- ✅ Implemented `Storage` class for data persistence
  - Saves/loads selected profile paths
  - Stores comment history per extension
  - Tracks last check timestamps
  - Detects new comments by comparing with stored data
- ✅ Created Flatpak packaging
  - Manifest file (`com.github.extensioncommentmonitor.yml`)
  - Desktop file for application launcher
  - AppData XML for app store metadata
  - Proper filesystem permissions for browser config directories
- ✅ Added Makefile for common tasks (install, run, build-flatpak, run-flatpak)
- ✅ Created comprehensive README.md

### Known Issues / Future Improvements
- [ ] Chrome Web Store comment fetching may need improvements for reliability
  - Current implementation uses web scraping which may break if Chrome Web Store changes
  - Consider using a proper HTML parser library (BeautifulSoup) for more robust parsing
  - May need to handle rate limiting or CAPTCHAs
- [ ] Add error handling UI for network failures
- [ ] Add settings/preferences window
- [ ] Add ability to manually add/remove profiles
- [ ] Improve comment display formatting
- [ ] Add comment search/filter functionality
- [ ] Add notification support for new comments
- [ ] Add background refresh capability

