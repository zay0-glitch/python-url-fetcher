import os
import sys
import json
from datetime import datetime
from urllib.parse import urlparse, unquote

def msg_good(msg):
    print(f"\033[92m[OK]\033[0m {msg}")

def msg_bad(msg):
    print(f"\033[91m[ERROR]\033[0m {msg}", file=sys.stderr)

try:
    import requests
except ImportError:
    msg_bad("requests isnt installed. get it with pip install requests. aborting...")
    sys.exit(1)

url = input("URL to download: ")

# Sanitize filename to prevent directory traversal
raw_filename = unquote(urlparse(url).path.split("/")[-1]) or "download"
filename = os.path.basename(raw_filename) 
dest = os.path.expanduser(f"~/Downloads/{filename}")

json_path = os.path.expanduser("~/Documents/download_log.json")

# Prompt for logging
wrote_json = False
while True:
    choice = input("Write a log? Y/N: ").lower()
    if choice in ("y", "n"):
        wrote_json = (choice == "y")
        break
    print("Thats not an option, pick again.")

try:
    # 1. Download the file first
    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        
        # Check server headers for a better filename
        cd = r.headers.get("Content-Disposition", "")
        if "filename" in cd:
            server_file = cd.split("filename")[-1].strip('"')
            filename = os.path.basename(unquote(server_file))
            dest = os.path.expanduser(f"~/Downloads/{filename}")

        with open(dest, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
    
    msg_good(f"saved to {dest}")

    # 2. If successful and they said yes, write the log AFTER download
    if wrote_json:
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                log = json.load(f)
        else:
            log = []
        
        log.append({
            "URL": url,
            "Filename": filename,
            "Time": datetime.now().strftime("%A, %B, %-d, %Y, %H:%M:%S"),
        })
        
        os.makedirs(os.path.dirname(json_path), exist_ok=True)
        with open(json_path, "w") as f:
            json.dump(log, f, indent=2)
            
        msg_good(f"log written to {json_path}")

except requests.RequestException as e:
    msg_bad(f"Download failed: {e}")
