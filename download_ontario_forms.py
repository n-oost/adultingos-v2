import requests
import json
import os
import concurrent.futures
import time
import random

API_BASE = "https://forms.mgcs.gov.on.ca/api/3/action"
OUTPUT_DIR = "forms/ontario"
MAX_WORKERS = 2  # Reduced to be polite
LIMIT = None 

def get_all_package_ids():
    print("Fetching list of all form packages...")
    url = f"{API_BASE}/package_list"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data.get('success'):
            return data['result']
    except Exception as e:
        print(f"Error fetching package list: {e}")
        return []
    return []

def get_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            # Add random delay to avoid rate limiting
            time.sleep(random.uniform(0.5, 1.5))
            
            response = requests.get(url, timeout=15)
            
            if response.status_code == 429:
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                print(f"Rate limited. Waiting {wait_time:.2f}s before retry {attempt+1}/{max_retries}...")
                time.sleep(wait_time)
                continue
                
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                raise e
            time.sleep(1)
    return None

def process_package(package_id):
    url = f"{API_BASE}/package_show?id={package_id}"
    try:
        response = get_with_retry(url)
        if not response:
            return

        try:
            data = response.json()
        except json.JSONDecodeError:
            print(f"Error decoding JSON for package {package_id} (Status: {response.status_code})")
            return

        if not data.get('success'):
            return
        
        package = data['result']
        title = package.get('title', 'Untitled')
        
        # Find PDF resources
        pdf_resources = [
            r for r in package.get('resources', []) 
            if r.get('format', '').upper() == 'PDF' and r.get('url')
        ]
        
        downloaded = []
        for res in pdf_resources:
            pdf_url = res['url']
            filename = pdf_url.split('/')[-1]
            # Sanitize filename
            safe_filename = "".join(c for c in filename if c.isalnum() or c in ('-','_','.'))
            if not safe_filename.lower().endswith('.pdf'):
                safe_filename += ".pdf"
                
            filepath = os.path.join(OUTPUT_DIR, safe_filename)
            
            if os.path.exists(filepath):
                # print(f"Skipping {safe_filename} (already exists)")
                continue
                
            # Download
            try:
                # print(f"Downloading {safe_filename}...")
                with requests.get(pdf_url, stream=True, timeout=30) as r:
                    r.raise_for_status()
                    with open(filepath, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            f.write(chunk)
                downloaded.append(safe_filename)
            except Exception as e:
                print(f"Failed to download {pdf_url}: {e}")
        
        if downloaded:
            return f"Downloaded {len(downloaded)} PDFs for '{title}'"
            
    except Exception as e:
        print(f"Error processing package {package_id}: {e}")

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    package_ids = get_all_package_ids()
    total = len(package_ids)
    print(f"Found {total} form packages.")
    
    # Optional limit for this run
    if LIMIT:
        print(f"Limiting download to first {LIMIT} packages for demonstration.")
        package_ids = package_ids[:LIMIT]
        
    print(f"Starting download with {MAX_WORKERS} workers...")
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_id = {executor.submit(process_package, pid): pid for pid in package_ids}
        
        count = 0
        for future in concurrent.futures.as_completed(future_to_id):
            result = future.result()
            if result:
                print(result)
                count += 1
                
    elapsed = time.time() - start_time
    print(f"\nDownload complete. Processed {len(package_ids)} packages in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    main()
