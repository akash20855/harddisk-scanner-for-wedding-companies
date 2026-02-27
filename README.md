# Kites Drive Scanner & Auto-Uploader

Automated system for scanning multiple Kites hard drives and uploading client data to Google Sheets with git tracking.

## Features

✅ **Automatic Drive Detection** - Detects when Kites/KIITES drives are plugged in  
✅ **Auto Scan & Upload** - Scans folder structure (Year/Month/Client) and uploads to Google Sheets  
✅ **Git Tracking** - Auto-commits every scan with timestamp and record count  
✅ **24/7 Monitoring** - Runs as macOS Launch Agent for permanent background monitoring  
✅ **Support for All Variants** - Handles "kites", "KITES", "kiites", "KIITES", and naming variations  

## Setup

### Files
- `scan_and_upload.py` - Manual scan script
- `auto_monitor.py` - Background monitoring service
- `git_helper.py` - Git commit automation
- `credentials.json` - Google API credentials (excluded from git)
- `.gitignore` - Excludes sensitive files

### Configuration
Edit the SPREADSHEET_ID in scan_and_upload.py with your Google Sheet:
```python
SPREADSHEET_ID = '1HpehIhAczHWpTPR7QRE0xXThN3JCqEZ0oi2feGsuwO4'
```

## Usage

### Run Manual Scan
```bash
cd "/Users/akash/untitled folder"
source venv/bin/activate
python3 scan_and_upload.py
```

### Check Git History
```bash
cd "/Users/akash/untitled folder"
git log --oneline
```

### View Scan Logs
```bash
ls scan_logs/
cat scan_logs/scan_*.txt
```

### Manage Auto-Monitor Service
```bash
# Stop the service
launchctl unload ~/Library/LaunchAgents/com.kites.monitor.plist

# Start the service
launchctl load ~/Library/LaunchAgents/com.kites.monitor.plist

# Check status
launchctl list | grep kites
```

## How It Works

1. **Auto-Monitor** checks every 10 seconds for mounted Kites drives
2. When a new drive is detected:
   - Scans the directory structure
   - Calculates folder sizes
   - Uploads data to Google Sheets
   - Creates a git commit with timestamp
3. **Scan logs** are stored in `scan_logs/` with detailed information
4. **Git commits** create an audit trail of all scans

## Example Commit
```
cffa79f (HEAD -> main) Auto: Scanned and uploaded 12 records - 2026-02-27_18-11-11
```

## Dependencies
- psutil
- google-auth-oauthlib
- google-auth-httplib2
- google-api-python-client
- git (built-in on macOS)

## Status
✅ System is running and monitoring for new drives!
