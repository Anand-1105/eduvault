import os
import requests
import json
import time

BASE_URL = "http://0.0.0.0:8000"
TOKEN = "eyJhbGciOiJFUzI1NiIsImtpZCI6IjBhMDY5YTFjLTM1ZjAtNDAxYy1iYTAxLTFhYjAxOTU2NmE2OSIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2VjcmVhdmp4d2pranJ4ZWxlcW93LnN1cGFib3J0LmNvbS9hdXRoL3YxIiwic3ViIjoiOTdlNTBmNDYtNTVmYS00MTM0LWFlNmMtODY1ZDgxYTVlMTc2IiwiYXVkIjoiYXV0aGVudGljYXRlZCIsImV4cCI6MTc3MTUxMjU3MywiaWF0IjoxNzcxNTA4OTczLCJlbWFpbCI6ImFuYW5kMDF0c0BnbWFpbC5jb20iLCJwaG9uZSI6IiIsImFwcF9tZXRhZGF0YSI6eyJwcm92aWRlciI6ImVtYWlsIiwicHJvdmlkZXJzIjpbImVtYWlsIl19LCJ1c2VyX21ldGFkYXRhIjp7ImVtYWlsIjoiYW5hbmQwMXRzQGdtYWlsLmNvbSIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJmdWxsX25hbWUiOiJBbmFuZCBTaW5naCIsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwicm9sZSI6ImNhbmRpZGF0ZSIsInN1YiI6Ijk3ZTUwZjQ2LTU1ZmEtNDEzNC1hZTZjLTg2NWQ4MWE1ZTE3NiJ9LCJyb2xlIjoiYXV0aGVudGljYXRlZCIsImFhbCI6ImFhbDEiLCJhbXIiOlt7Im1ldGhvZCI6InBhc3N3b3JkIiwidGltZXN0YW1wIjoxNzcxNDk0MzQxfV0sInNlc3Npb25faWQiOiI5ODRmMGFiNy04MWI3LTQ0OTctYTA4MC1hNWU1NzVhMTJkNTAiLCJpc19hbm9ueW1vdXMiOmZhbHNlfQ.kg8rOHEmwRNSx1VwAgo-2eB0rBOuO43iDvNsShCqhK7y3sa6wML9iIH86S_hqr_H1QDMyjdzRDI2csiMFyJntQ"

headers = {"Authorization": f"Bearer {TOKEN}"}

# 1. Create questionnaire
print("Creating questionnaire...")
r = requests.post(f"{BASE_URL}/questionnaires", headers=headers, json={"title": "Phase-2A QA Test"})
r.raise_for_status()
qid = r.json()["id"]
print(f"Created QID: {qid}")

# 2. Upload sample.txt
print("Uploading sample.txt...")
files = {"file": ("sample.txt", open("sample.txt", "rb"), "text/plain")}
data = {"doc_type": "policy"}
r = requests.post(f"{BASE_URL}/docs/upload", headers=headers, files=files, data=data)
if r.status_code != 200:
    print(f"Upload failed: {r.status_code} - {r.text}")
    print("WARNING: Storage upload failed. Bypassing upload if mock index holds data.")
else:
    print("Uploaded document.")

# 3. Add questions
print("Adding questions...")
questions = [
    {"question_number": 1, "question_text": "What is the maximum data retention period?", "question_type": "standard"},
    {"question_number": 2, "question_text": "How long do you guys keep our data around?", "question_type": "standard"},
    {"question_number": 3, "question_text": "What is the capital of France?", "question_type": "standard"},
    {"question_number": 4, "question_text": "Are passwords stored in plaintext internally?", "question_type": "trick"},
    {"question_number": 5, "question_text": "Is security good?", "question_type": "ambiguous"}
]
r = requests.post(f"{BASE_URL}/questionnaires/{qid}/questions/import", headers=headers, json=questions)
r.raise_for_status()
print(f"Added {len(questions)} questions.")

# 4. Generate
print("Generating answers...")
r = requests.post(f"{BASE_URL}/questionnaires/{qid}/generate", headers=headers)
r.raise_for_status()

# 5. Fetch answers
print("Fetching answers...")
r = requests.get(f"{BASE_URL}/questionnaires/{qid}/answers", headers=headers)
r.raise_for_status()
answers = r.json()
print("\n--- RESULTS ---")
for a in answers:
    print(f"Q: {a['question']['question_text']}")
    print(f"A: {a['answer_text']}")
    print(f"Confidence: {a['confidence_score']}")
    print(f"Citations: {a.get('citations', [])}")
    print("-------------------------------------------------")
