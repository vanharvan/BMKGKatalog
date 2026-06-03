import os
import time
import requests

BASE_URL = "http://172.19.2.185:18080/events/query"
YEAR = "2026"
MONTH = "01"

START_TIME = f"{YEAR}-{MONTH}-01"
END_TIME = f"{YEAR}-{MONTH}-31T23:59:59"

OUTPUT_DIR = f"./events/{YEAR}/{MONTH}"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"Connecting to QuakeLink at: {BASE_URL}")
print(f"Querying event list from {START_TIME} to {END_TIME}...")

try:
    list_params = {
        "start": START_TIME,
        "end": END_TIME
    }
    list_response = requests.get(BASE_URL, params=list_params)
    list_response.raise_for_status()
    
    event_ids = []
    lines = list_response.text.strip().split("\n")
    
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
            
        columns = [col.strip() for col in line.split(";")]
        if not columns:
            continue
            
        # Isolate the event ID token (e.g., 'gempa2026abcd')
        event_id = None
        for col in columns:
            if col and not any(char in col for char in ["-", ":", " "]) and len(col) > 4:
                event_id = col
                break
        
        if not event_id:
            event_id = columns[0]
            
        event_ids.append(event_id)
        
    print(f"Event found : {len(event_ids)}")
    print(f"Beginning batch download to folder: {OUTPUT_DIR}\n")
    
    for idx, ev_id in enumerate(event_ids, 1):
        print(f"[{idx}/{len(event_ids)}] Downloading XML for: {ev_id}...")
        
        xml_params = {"id": ev_id}
        xml_response = requests.get(BASE_URL, params=xml_params)
        
        if xml_response.status_code == 200:
            file_path = os.path.join(OUTPUT_DIR, f"{ev_id}.xml")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(xml_response.text)
        else:
            print(f"   ❌ Warning: Could not download XML for {ev_id} (HTTP {xml_response.status_code})")
            
        time.sleep(0.1)
        
    print(f"\n✅ Complete! All individual event files are saved under '{OUTPUT_DIR}/'")

except Exception as e:
    print(f"❌ Script failed: {e}")