import os
import subprocess
from datetime import datetime

def git_commit_scan(record_count):
    """Commit scan results to git with timestamp"""
    try:
        repo_path = "/Users/akash/untitled folder"
        
        # Create a scan log file
        log_dir = os.path.join(repo_path, "scan_logs")
        os.makedirs(log_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        log_file = os.path.join(log_dir, f"scan_{timestamp}.txt")
        
        # Write scan results
        with open(log_file, 'w') as f:
            f.write(f"Scan Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Records Updated: {record_count}\n")
            f.write(f"Status: Success\n")
        
        # Add to git
        os.chdir(repo_path)
        
        # Stage the changes
        subprocess.run(["git", "add", "."], check=True, capture_output=True)
        
        # Check if there are changes to commit
        result = subprocess.run(["git", "diff", "--cached", "--quiet"], capture_output=True)
        if result.returncode != 0:  # There are changes
            commit_msg = f"Auto: Scanned and uploaded {record_count} records - {timestamp}"
            subprocess.run(["git", "commit", "-m", commit_msg], check=True, capture_output=True)
            print(f"✅ Git commit: {commit_msg}")
        else:
            print(f"ℹ️  No changes to commit (already up-to-date)")
            
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Git commit error: {e}")
    except Exception as e:
        print(f"⚠️  Error during git commit: {e}")

def get_git_log():
    """Get recent git commits"""
    try:
        repo_path = "/Users/akash/untitled folder"
        os.chdir(repo_path)
        result = subprocess.run(["git", "log", "--oneline", "-10"], 
                              capture_output=True, text=True, check=True)
        return result.stdout
    except Exception as e:
        return f"Error getting git log: {e}"
