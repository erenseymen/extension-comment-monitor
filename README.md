# Extension Comment Monitor

A modern GTK4 application that monitors comments on your installed Chrome and Brave browser extensions. It provides an RSS reader-like interface to browse and filter extension comments from the Chrome Web Store.

## Features

- 🔍 **Automatic Profile Detection**: Automatically finds Chrome and Brave browser profiles
- 📦 **Extension Discovery**: Lists all installed extensions from selected profiles
- 💬 **Comment Monitoring**: Fetches and displays comments from Chrome Web Store
- 🔄 **Update Filtering**: Filter to show only extensions with new comments
- 💾 **Data Persistence**: Saves your preferences and comment history
- 📦 **Flatpak Ready**: Packaged for easy distribution via Flatpak

## Requirements

- Python 3.10+
- GTK4 and libadwaita
- PyGObject

## Installation

### Development

1. Install dependencies:
```bash
make install
# or
pip3 install -r requirements.txt
```

2. Run the application:
```bash
make run
# or
python3 src/main.py
```

### Flatpak

1. Build and install:
```bash
make build-flatpak
```

2. Run:
```bash
make run-flatpak
# or
flatpak run com.github.extensioncommentmonitor
```

## Usage

1. **First Run**: On first launch, the app will detect available browser profiles (Chrome, Brave) and ask you to select which ones to monitor.

2. **Main Interface**: 
   - Left sidebar: List of all extensions from selected profiles
   - Right panel: Comments feed for the selected extension
   - Filter toggle: "Show Updated Only" to filter extensions with new comments

3. **Refresh**: Click the refresh button to fetch latest comments from Chrome Web Store.

## Project Structure

```
.
├── src/
│   ├── main.py                          # Application entry point
│   └── extension_comment_monitor/
│       ├── __init__.py
│       ├── app.py                       # Main GTK application
│       ├── browser_profiles.py          # Browser profile detection
│       ├── extensions.py                # Extension discovery
│       ├── comment_fetcher.py           # Chrome Web Store comment fetching
│       └── storage.py                   # Data persistence
├── flatpak/                             # Flatpak packaging files
│   ├── com.github.extensioncommentmonitor.yml
│   ├── com.github.extensioncommentmonitor.desktop
│   └── com.github.extensioncommentmonitor.appdata.xml
├── requirements.txt
├── Makefile
└── tasks.md                              # Development progress tracking
```

## Development

See `tasks.md` for development progress and task tracking.

## Notes

- Chrome Web Store doesn't have a public API, so comment fetching relies on web scraping. This may need improvements for reliability.
- The app requires read access to browser profile directories to discover extensions.
- Comment fetching may be rate-limited by Chrome Web Store.

## License

MIT

