import requests
import time
import json
import argparse
from pathlib import Path
from datetime import datetime

BASE_URL = "http://localhost:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}


def benchmark_file(file_path):
    file_path = Path(file_path)
    file_size_mb = file_path.stat().st_size / 1024 / 1024
    
    print(f"Benchmarking: {file_path.name} ({file_size_mb:.2f} MB)")
    
    start_time = time.time()
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.name, f, 'application/pdf')}
        data = {'doc_type': 'policy'}
        response = requests.post(f"{BASE_URL}/docs/upload", files=files, data=data, headers=AUTH_HEADERS)
    
    if response.status_code != 200:
        print(f"  Upload failed: {response.status_code}")
        return None
    
    doc_id = response.json().get('id')
    upload_time = time.time() - start_time
    
    # Wait for ingestion
    ingest_start = time.time()
    while True:
        status_resp = requests.get(f"{BASE_URL}/docs/{doc_id}", headers=AUTH_HEADERS)
        if status_resp.status_code == 200:
            status_data = status_resp.json()
            if status_data.get('embedding_status') == 'done':
                ingest_time = time.time() - ingest_start
                chunk_count = status_data.get('chunk_count', 0)
                return {
                    'file_name': file_path.name,
                    'file_size_mb': file_size_mb,
                    'upload_time': upload_time,
                    'ingest_time': ingest_time,
                    'total_time': upload_time + ingest_time,
                    'chunk_count': chunk_count,
                    'chunks_per_sec': chunk_count / ingest_time if ingest_time > 0 else 0
                }
            elif status_data.get('embedding_status') == 'error':
                print(f"  Ingestion failed for {file_path.name}")
                return None
        time.sleep(2)
        if time.time() - ingest_start > 600: # 10 min timeout
            print(f"  Timeout for {file_path.name}")
            return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=str, default="5,10,15,20,30,40,50")
    parser.add_argument("--iterations", type=int, default=1)
    parser.add_argument("--output", type=str, default="test_data/results/ingestion_benchmark.json")
    args = parser.parse_args()
    
    sizes = [s.strip() for s in args.sizes.split(",")]
    all_results = []
    
    for size in sizes:
        file_path = f"test_data/pdfs/doc_{size}mb.pdf"
        if not Path(file_path).exists():
            print(f"File not found: {file_path}")
            continue
            
        for i in range(args.iterations):
            res = benchmark_file(file_path)
            if res:
                all_results.append(res)
            time.sleep(5)
            
    # Save results
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'results': all_results
        }, f, indent=2)
    print(f"Results saved to {args.output}")

if __name__ == "__main__":
    main()
