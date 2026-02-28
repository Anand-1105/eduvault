import requests
import time
import threading
import json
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

def run_generation(user_id, questions_count, results):
    # 1. Create Questionnaire
    payload = {
        "title": f"Concurrent Test User {user_id}",
        "vendor_name": "StressTest"
    }
    resp = requests.post(f"{BASE_URL}/questionnaires", json=payload, headers=AUTH_HEADERS)
    if resp.status_code != 200:
        results.append({"user": user_id, "status": "failed_create", "error": resp.text})
        return
    
    qid = resp.json()['id']
    
    # 2. Add 20 questions (smaller set for concurrency test)
    questions = []
    for i in range(questions_count):
        questions.append({
            "question_number": i+1,
            "question_text": f"Question {i+1} for user {user_id}?",
            "question_type": "standard"
        })
    
    import_resp = requests.post(f"{BASE_URL}/questionnaires/{qid}/questions/import", json=questions, headers=AUTH_HEADERS)
    if import_resp.status_code != 200:
        results.append({"user": user_id, "status": "failed_import", "error": import_resp.text})
        return

    # 3. Trigger Generation
    start = time.time()
    gen_resp = requests.post(f"{BASE_URL}/questionnaires/{qid}/generate", headers=AUTH_HEADERS)
    end = time.time()
    
    if gen_resp.status_code == 200:
        results.append({
            "user": user_id,
            "status": "success",
            "latency": end - start,
            "questions": questions_count
        })
    else:
        results.append({
            "user": user_id, 
            "status": "failed_gen", 
            "error": gen_resp.text,
            "latency": end - start
        })

def run_phase_4c(concurrent_users=5, questions_per_user=20):
    print(f"\n{Colors.BLUE}======================================================================{Colors.END}")
    print(f"{Colors.BLUE}                PHASE 4C: Concurrent Users Testing                    {Colors.END}")
    print(f"{Colors.BLUE}======================================================================{Colors.END}")
    print(f"Simulating {concurrent_users} users generating {questions_per_user} answers each...\n")

    threads = []
    results = []
    
    start_all = time.time()
    for i in range(concurrent_users):
        t = threading.Thread(target=run_generation, args=(i+1, questions_per_user, results))
        threads.append(t)
        t.start()
        print(f"  [START] User {i+1} triggered.")

    for t in threads:
        t.join()
    
    end_all = time.time()
    total_time = end_all - start_all
    
    print(f"\n{Colors.GREEN}======================================================================{Colors.END}")
    print(f"{Colors.GREEN}                         PHASE 4C COMPLETE                            {Colors.END}")
    print(f"{Colors.GREEN}======================================================================{Colors.END}")
    
    success_count = sum(1 for r in results if r['status'] == 'success')
    print(f"Successful Generations: {success_count}/{concurrent_users}")
    print(f"Total Test Duration:    {total_time:.2f}s")
    
    if success_count > 0:
        avg_latency = sum(r['latency'] for r in results if r['status'] == 'success') / success_count
        print(f"Avg Latency per User:   {avg_latency:.2f}s")
    
    # Check for errors
    errors = [r for r in results if r['status'] != 'success']
    if errors:
        print(f"\n{Colors.RED}Encountered {len(errors)} errors during test:{Colors.END}")
        for err in errors:
            print(f"  User {err['user']}: {err['status']} - {err.get('error', 'No detail')}")

    # Save results
    report = {
        "timestamp": datetime.now().isoformat(),
        "concurrent_users": concurrent_users,
        "questions_per_user": questions_per_user,
        "success_rate": f"{success_count}/{concurrent_users}",
        "total_duration": total_time,
        "avg_user_latency": avg_latency if success_count > 0 else 0,
        "raw_results": results
    }
    os.makedirs("test_data/results", exist_ok=True)
    with open("test_data/results/4c_results.json", 'w') as f:
        json.dump(report, f, indent=2)
    print(f"\nResults saved to: test_data/results/4c_results.json")

if __name__ == "__main__":
    run_phase_4c()
