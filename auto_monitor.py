import os
import psutil
import time
from googleapiclient.discovery import build
from google.oauth2 import service_account
import threading
from git_helper import git_commit_scan

# --- CONFIGURATION ---
SPREADSHEET_ID = '1HpehIhAczHWpTPR7QRE0xXThN3JCqEZ0oi2feGsuwO4'
RANGE_NAME = 'Sheet1!A2'
SERVICE_ACCOUNT_FILE = 'credentials.json'
MONITOR_INTERVAL = 10  # Check for new drives every 10 seconds

# Track previously seen drives
seen_drives = set()

def get_all_kites_drives():
    """Get all currently mounted Kites drives"""
    drives = []
    for part in psutil.disk_partitions():
        mount_lower = part.mountpoint.lower()
        if 'kites' in mount_lower or 'kiites' in mount_lower:
            drives.append(part.mountpoint)
    return sorted(drives)

def get_folder_size(path):
    """Calculate folder size in GB"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total_size += os.path.getsize(fp)
                except (OSError, FileNotFoundError):
                    pass
    except (OSError, PermissionError):
        pass
    return round(total_size / (1024**3), 2)

def scan_and_upload(drive_path=None):
    """Scan Kites drives and upload to Google Sheets"""
    if drive_path:
        drives = [drive_path]
    else:
        drives = get_all_kites_drives()
    
    if not drives:
        return 0

    data_to_save = []
    
    # Process all Kites drives
    for drive_path in drives:
        try:
            # Structure: Drive/Year/Month/Client
            for year in os.listdir(drive_path):
                year_path = os.path.join(drive_path, year)
                if os.path.isdir(year_path) and year.isdigit():
                    for month in os.listdir(year_path):
                        month_path = os.path.join(year_path, month)
                        if os.path.isdir(month_path):
                            for client in os.listdir(month_path):
                                client_path = os.path.join(month_path, client)
                                if os.path.isdir(client_path):
                                    size = get_folder_size(client_path)
                                    data_to_save.append([os.path.basename(drive_path), year, month, client, f"{size} GB", client_path])
        except (OSError, PermissionError) as e:
            print(f"Error scanning {drive_path}: {e}")
            continue

    if not data_to_save:
        return 0

    # --- GOOGLE SHEETS API ---
    try:
        creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)
        service = build('sheets', 'v4', credentials=creds)
        
        body = {'values': data_to_save}
        service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME,
            valueInputOption="USER_ENTERED", body=body).execute()
        
        # Commit to git
        git_commit_scan(len(data_to_save))
        return len(data_to_save)
    except Exception as e:
        print(f"Error uploading to sheets: {e}")
        return 0

def monitor_drives():
    """Monitor for new Kites drives being plugged in"""
    global seen_drives
    
    print("⏳ Auto-monitor started. Watching for Kites drives...")
    print(f"   Checking every {MONITOR_INTERVAL} seconds\n")
    
    # Initial scan
    initial_drives = set(get_all_kites_drives())
    seen_drives = initial_drives
    
    if initial_drives:
        print(f"📌 Found {len(initial_drives)} drive(s):")
        for drive in sorted(initial_drives):
            print(f"   - {drive}")
        count = scan_and_upload()
        print(f"✅ Uploaded {count} records\n")
    
    # Monitoring loop
    while True:
        try:
            time.sleep(MONITOR_INTERVAL)
            current_drives = set(get_all_kites_drives())
            
            # Check for newly plugged drives
            new_drives = current_drives - seen_drives
            removed_drives = seen_drives - current_drives
            
            if new_drives:
                print(f"\n🔌 NEW DRIVE DETECTED: {', '.join(sorted(new_drives))}")
                for drive in sorted(new_drives):
                    count = scan_and_upload(drive)
                    print(f"✅ Uploaded {count} records from {os.path.basename(drive)}")
                seen_drives = current_drives
            
            if removed_drives:
                print(f"\n❌ Drive disconnected: {', '.join(sorted(removed_drives))}")
                seen_drives = current_drives
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Monitor stopped by user")
            break
        except Exception as e:
            print(f"⚠️  Error during monitoring: {e}")

if __name__ == "__main__":
    # Run in foreground (press Ctrl+C to stop)
    monitor_drives()
