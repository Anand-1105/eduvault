import requests
import time
import json
import psutil
import os
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def run_phase_4b():
    print(f"\n{Colors.BLUE}======================================================================{Colors.END}")
    print(f"{Colors.BLUE}                PHASE 4B: Large Questionnaire Load                    {Colors.END}")
    print(f"{Colors.BLUE}======================================================================{Colors.END}")

    # 1. Create Questionnaire
    print(f"\n1. Creating 200-question questionnaire...")
    payload = {
        "title": "Stress Test: 200 Questions",
        "vendor_name": "LoadTest Corp"
    }
    resp = requests.post(f"{BASE_URL}/questionnaires", json=payload, headers=AUTH_HEADERS)
    if resp.status_code != 200:
        print(f"{Colors.RED}[FAIL] Failed to create questionnaire: {resp.status_code}{Colors.END}")
        return
    
    qid = resp.json()['id']
    print(f"   [OK] Created Questionnaire ID: {qid}")

    # 2. Import Questions
    questions_file = "test_data/questions_200.json"
    if not os.path.exists(questions_file):
        print(f"{Colors.RED}[FAIL] Questions file not found!{Colors.END}")
        return
        
    with open(questions_file, 'r') as f:
        questions_data = json.load(f)
    
    print(f"2. Importing {len(questions_data)} questions...")
    import_resp = requests.post(f"{BASE_URL}/questionnaires/{qid}/questions/import", json=questions_data, headers=AUTH_HEADERS)
    if import_resp.status_code != 200:
        print(f"{Colors.RED}[FAIL] Failed to import questions: {import_resp.status_code}{Colors.END}")
        return
    print(f"   [OK] Imported {import_resp.json()['imported']} questions")

    # 3. Trigger Generation and Measure Latency
    print(f"3. Triggering AI generation for 200 questions...")
    start_time = time.time()
    start_memory = get_memory_usage()
    
    gen_resp = requests.post(f"{BASE_URL}/questionnaires/{qid}/generate", headers=AUTH_HEADERS, timeout=600)
    
    end_time = time.time()
    end_memory = get_memory_usage()
    
    duration = end_time - start_time
    mem_delta = end_memory - start_memory
    
    if gen_resp.status_code == 200:
        res = gen_resp.json()
        print(f"\n{Colors.GREEN}======================================================================{Colors.END}")
        print(f"{Colors.GREEN}                         PHASE 4B COMPLETE                            {Colors.END}")
        print(f"{Colors.GREEN}======================================================================{Colors.END}")
        print(f"Total Questions: {res['total']}")
        print(f"Answered:        {res['answered']}")
        print(f"Errors:          {len(res['errors'])}")
        print(f"Total Latency:   {duration:.2f}s")
        print(f"Avg Latency/Q:   {duration/res['total']:.4f}s")
        print(f"Memory Delta:    {mem_delta:.2f} MB")
        
        # Save results
        results = {
            "timestamp": datetime.now().isoformat(),
            "total_questions": res['total'],
            "answered": res['answered'],
            "errors": len(res['errors']),
            "total_latency_sec": duration,
            "avg_latency_per_q": duration/res['total'],
            "memory_delta_mb": mem_delta
        }
        os.makedirs("test_data/results", exist_ok=True)
        with open("test_data/results/4b_results.json", 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: test_data/results/4b_results.json")
    else:
        print(f"{Colors.RED}[FAIL] Generation triggered but failed with status {gen_resp.status_code}{Colors.END}")
        print(f"Error: {gen_resp.text}")

if __name__ == "__main__":
    run_phase_4b()
