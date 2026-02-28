import requests
import time
import json
import argparse
import threading
from pathlib import Path
from datetime import datetime

BASE_URL = "http://localhost:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}


def upload_file(file_path, results):
    file_path = Path(file_path)
    print(f"  Starting concurrent upload: {file_path.name}")
    
    start_time = time.time()
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'application/pdf')}
            data = {'doc_type': 'policy'}
            response = requests.post(f"{BASE_URL}/docs/upload", files=files, data=data, headers=AUTH_HEADERS, timeout=300)
            
        if response.status_code == 200:
            doc_id = response.json().get('id')
            # Wait for ingestion
            ingest_start = time.time()
            while True:
                status_resp = requests.get(f"{BASE_URL}/docs/{doc_id}", headers=AUTH_HEADERS)
                if status_resp.status_code == 200:
                    status_data = status_resp.json()
                    if status_data.get('embedding_status') == 'done':
                        results.append({
                            'file': file_path.name,
                            'total_time': time.time() - start_time,
                            'status': 'success'
                        })
                        break
                    elif status_data.get('embedding_status') == 'error':
                        results.append({'file': file_path.name, 'status': 'error'})
                        break
                time.sleep(2)
                if time.time() - ingest_start > 300:
                    results.append({'file': file_path.name, 'status': 'timeout'})
                    break
        else:
            results.append({'file': file_path.name, 'status': f'failed_{response.status_code}'})
    except Exception as e:
        results.append({'file': file_path.name, 'status': f'exception_{str(e)}'})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrent", type=int, default=5)
    parser.add_argument("--file", type=str, default="test_data/pdfs/doc_10mb.pdf")
    parser.add_argument("--output", type=str, default="test_data/results/concurrent_results.json")
    args = parser.parse_args()
    
    threads = []
    results = []
    
    print(f"Starting {args.concurrent} concurrent uploads of {args.file}...")
    
    for i in range(args.concurrent):
        t = threading.Thread(target=upload_file, args=(args.file, results))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()
        
    print(f"All concurrent uploads finished. Success: {len([r for r in results if r['status'] == 'success'])}/{len(results)}")
    
    with open(args.output, 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'results': results
        }, f, indent=2)

if __name__ == "__main__":
    main()
