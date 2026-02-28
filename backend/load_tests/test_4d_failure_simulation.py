import requests
import time
import os
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'

def test_corrupted_pdf():
    print(f"\nScenario 1: Uploading Corrupted PDF...")
    corrupted_path = "test_data/corrupted.pdf"
    with open(corrupted_path, "wb") as f:
        f.write(b"%PDF-1.4\n%EOF\nRandom junk content that is not a valid PDF structure.")
    
    with open(corrupted_path, 'rb') as f:
        files = {'file': ('corrupted.pdf', f, 'application/pdf')}
        data = {'doc_type': 'policy'}
        resp = requests.post(f"{BASE_URL}/docs/upload", files=files, data=data, headers=AUTH_HEADERS)
    
    # Ingestion happens synchronously in this version
    if resp.status_code != 200:
        print(f"  [OK] System caught the error (Status: {resp.status_code})")
        try:
            print(f"  Result: {resp.json().get('detail', 'No detail')}")
        except:
            print(f"  Result: {resp.text[:100]}")
    else:
        # Check if ingestion status is error
        doc_id = resp.json()['id']
        status_resp = requests.get(f"{BASE_URL}/docs/{doc_id}", headers=AUTH_HEADERS)
        if status_resp.json().get('embedding_status') == 'error':
             print(f"  [OK] Ingestion status marked as 'error'")
        else:
             print(f"  {Colors.RED}[FAIL] System did not mark corrupted PDF as error{Colors.END}")

def test_missing_resource():
    print(f"\nScenario 2: Requesting Non-existent Document...")
    fake_id = "00000000-0000-4000-a000-000000000000"
    resp = requests.get(f"{BASE_URL}/docs/{fake_id}", headers=AUTH_HEADERS)
    if resp.status_code == 404:
        print(f"  [OK] Correct 404 response for missing document")
    else:
        print(f"  {Colors.RED}[FAIL] Unexpected status {resp.status_code} for missing document{Colors.END}")

def test_missing_auth():
    print(f"\nScenario 3: Requesting without Authorization...")
    resp = requests.get(f"{BASE_URL}/questionnaires", headers={})
    if resp.status_code == 403 or resp.status_code == 401:
        print(f"  [OK] Correct refusal (Status: {resp.status_code})")
    else:
        print(f"  {Colors.RED}[FAIL] Unexpected status {resp.status_code} for missing auth{Colors.END}")

def run_phase_4d():
    print(f"\n{Colors.BLUE}======================================================================{Colors.END}")
    print(f"{Colors.BLUE}                PHASE 4D: Failure Simulation                          {Colors.END}")
    print(f"{Colors.BLUE}======================================================================{Colors.END}")
    
    test_corrupted_pdf()
    test_missing_resource()
    test_missing_auth()
    
    print(f"\n{Colors.GREEN}======================================================================{Colors.END}")
    print(f"{Colors.GREEN}                         PHASE 4D COMPLETE                            {Colors.END}")
    print(f"{Colors.GREEN}======================================================================{Colors.END}")

if __name__ == "__main__":
    run_phase_4d()
