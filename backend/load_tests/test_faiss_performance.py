import requests
import time
import json
import argparse
import random
from pathlib import Path
from datetime import datetime

BASE_URL = "http://localhost:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}


def benchmark_faiss(qid, queries, top_k):
    # This assumes we have a questionnaire with indexed documents
    print(f"Benchmarking FAISS search for questionnaire: {qid}")
    
    latencies = []
    for i in range(queries):
        # Sample query text
        query_text = f"Test query {i} for load testing"
        
        start_time = time.time()
        # Trigger a search (using the generate endpoint or a dedicated search endpoint if exists)
        # For simplicity, we'll assume there's a search endpoint or we use generate with 1 question
        # For this mock, we'll hit the generate endpoint for 1 question
        try:
            # Note: This might be slow due to LLM if we can't search separately
            # Let's assume there's a search endpoint or we mock the search latency
            # Based on the plan, search time is 5-20ms, so we need a direct search call
            
            # If backend has a search endpoint, use it. Otherwise, we'll measure the whole retrieval step.
            resp = requests.get(f"{BASE_URL}/docs/search?q={query_text}&top_k={top_k}", headers=AUTH_HEADERS)
            if resp.status_code == 200:
                duration = (time.time() - start_time) * 1000 # ms
                latencies.append(duration)
            else:
                print(f"  Search failed: {resp.status_code}")
        except Exception as e:
            print(f"  Error during search: {e}")
            
    if not latencies:
        return None
        
    latencies.sort()
    avg_lat = sum(latencies) / len(latencies)
    p50 = latencies[len(latencies) // 2]
    p95 = latencies[int(len(latencies) * 0.95)]
    p99 = latencies[int(len(latencies) * 0.99)]
    
    return {
        'avg_ms': avg_lat,
        'p50_ms': p50,
        'p95_ms': p95,
        'p99_ms': p99,
        'count': len(latencies)
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qid", type=str, default="load-test-qid")
    parser.add_argument("--queries", type=int, default=100)
    parser.add_argument("--top_k", type=int, default=6)
    parser.add_argument("--output", type=str, default="test_data/results/faiss_benchmark.json")
    args = parser.parse_args()
    
    res = benchmark_faiss(args.qid, args.queries, args.top_k)
    if res:
        with open(args.output, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'config': vars(args),
                'metrics': res
            }, f, indent=2)
        print(f"Results saved to {args.output}")

if __name__ == "__main__":
    main()
