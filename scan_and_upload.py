import os
import psutil # pip install psutil
from googleapiclient.discovery import build
from google.oauth2 import service_account
from git_helper import git_commit_scan

# --- CONFIGURATION ---
SPREADSHEET_ID = '1HpehIhAczHWpTPR7QRE0xXThN3JCqEZ0oi2feGsuwO4'
RANGE_NAME = 'Sheet1!A2' # Adjust to your sheet name
SERVICE_ACCOUNT_FILE = 'credentials.json'

def get_all_kites_drives():
    # Looks for all drives containing "kites" or "kiites" (case-insensitive)
    drives = []
    for part in psutil.disk_partitions():
        mount_lower = part.mountpoint.lower()
        if ('kites' in mount_lower or 'kiites' in mount_lower) or (os.name == 'nt' and ('kites' in part.device.lower() or 'kiites' in part.device.lower())):
            drives.append(part.mountpoint)
    return drives

def get_folder_size(path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)
    # Convert to GB for readability
    return round(total_size / (1024**3), 2)

def scan_and_upload():
    drives = get_all_kites_drives()
    if not drives:
        print("No 'Kites' drives detected.")
        return

    data_to_save = []
    
    # Process all Kites drives
    for drive_path in drives:
        # Structure: Drive/Year/Month/Client
        for year in os.listdir(drive_path):
            year_path = os.path.join(drive_path, year)
            if os.path.isdir(year_path) and year.isdigit(): # e.g., 2025, 2026
                for month in os.listdir(year_path):
                    month_path = os.path.join(year_path, month)
                    if os.path.isdir(month_path):
                        for client in os.listdir(month_path):
                            client_path = os.path.join(month_path, client)
                            if os.path.isdir(client_path):
                                size = get_folder_size(client_path)
                                # Data row: Drive, Year, Month, Client, Size (GB), Path
                                data_to_save.append([os.path.basename(drive_path), year, month, client, f"{size} GB", client_path])

    # --- GOOGLE SHEETS API ---
    creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)
    service = build('sheets', 'v4', credentials=creds)
    
    body = {'values': data_to_save}
    service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME,
        valueInputOption="USER_ENTERED", body=body).execute()
    
    print(f"Successfully updated {len(data_to_save)} records.")
    
    # Commit to git
    git_commit_scan(len(data_to_save))

if __name__ == "__main__":
    scan_and_upload()
