import os
import httpx
import json
import time
import psycopg2
import uuid
import asyncio

BASE_URL = "http://localhost:8000"
TOKEN = "eyJhbGciOiJFUzI1NiIsImtpZCI6IjBhMDY5YTFjLTM1ZjAtNDAxYy1iYTAxLTFhYjAxOTU2NmE2OSIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2VjcmVhdmp4d2pranJ4ZWxlcW93LnN1cGFib3J0LmNvbS9hdXRoL3YxIiwic3ViIjoiOTdlNTBmNDYtNTVmYS00MTM0LWFlNmMtODY1ZDgxYTVlMTc2IiwiYXVkIjoiYXV0aGVudGljYXRlZCIsImV4cCI6MTc3MTUxMjU3MywiaWF0IjoxNzcxNTA4OTczLCJlbWFpbCI6ImFuYW5kMDF0c0BnbWFpbC5jb20iLCJwaG9uZSI6IiIsImFwcF9tZXRhZGF0YSI6eyJwcm92aWRlciI6ImVtYWlsIiwicHJvdmlkZXJzIjpbImVtYWlsIl19LCJ1c2VyX21ldGFkYXRhIjp7ImVtYWlsIjoiYW5hbmQwMXRzQGdtYWlsLmNvbSIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJmdWxsX25hbWUiOiJBbmFuZCBTaW5naCIsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwicm9sZSI6ImNhbmRpZGF0ZSIsInN1YiI6Ijk3ZTUwZjQ2LTU1ZmEtNDEzNC1hZTZjLTg2NWQ4MWE1ZTE3NiJ9LCJyb2xlIjoiYXV0aGVudGljYXRlZCIsImFhbCI6ImFhbDEiLCJhbXIiOlt7Im1ldGhvZCI6InBhc3N3b3JkIiwidGltZXN0YW1wIjoxNzcxNDk0MzQxfV0sInNlc3Npb25faWQiOiI5ODRmMGFiNy04MWI3LTQ0OTctYTA4MC1hNWU1NzVhMTJkNTAiLCJpc19hbm9ueW1vdXMiOmZhbHNlfQ.kg8rOHEmwRNSx1VwAgo-2eB0rBOuO43iDvNsShCqhK7y3sa6wML9iIH86S_hqr_H1QDMyjdzRDI2csiMFyJntQ"

headers = {"Authorization": f"Bearer {TOKEN}"}

def seed_mock_db():
    print("[INIT] Seeding Mock User directly to local Postgres DB...")
    # Using local port 5432 since we're running from the host
    conn_str = "host=localhost port=5432 dbname=postgres user=postgres password=password"
    try:
        conn = psycopg2.connect(conn_str)
        conn.autocommit = True
        cur = conn.cursor()
        
        # Insert Mock Organization
        org_id = "00000000-0000-0000-0000-000000000001"
        cur.execute("""
            INSERT INTO organizations (id, name, slug, plan, max_users, created_at)
            VALUES (%s, 'Test Org', 'test-org', 'pro', 10, NOW())
            ON CONFLICT (id) DO NOTHING;
        """, (org_id,))

        # Insert Mock User mapping to the Org
        user_id = "97e50f46-55fa-4134-ae6c-865d81a5e176"
        cur.execute("""
            INSERT INTO users (id, email, org_id, full_name, role)
            VALUES (%s, 'anand01ts@gmail.com', %s, 'Anand Singh', 'admin')
            ON CONFLICT (id) DO NOTHING;
        """, (user_id, org_id))
        
        print("[SUCCESS] Mock DB successfully seeded.")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Failed to seed Mock DB: {e}")

async def run_phase_2a():
    print("\n--- PHASE 2A: Retrieval Accuracy ---")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        # 1. Create questionnaire
        print("Creating questionnaire...")
        r = await client.post(f"{BASE_URL}/questionnaires", headers=headers, json={"title": "Phase-2A QA Test"})
        r.raise_for_status()
        qid = r.json()["id"]
        print(f"Created QID: {qid}")

        # 2. Upload test document
        print("Uploading test_policy.txt...")
        # Path fix for test_policy.txt
        policy_path = "C:/Users/anand/Desktop/almabase/test_policy.txt"
        with open(policy_path, "rb") as f:
            files = {"file": ("test_policy.txt", f, "text/plain")}
            data = {"doc_type": "policy", "version_label": "v1"}
            r = await client.post(f"{BASE_URL}/docs/upload", headers=headers, files=files, data=data)
        
        if r.status_code == 200:
            print("[DOC] Uploaded document.")
            # Wait for FAISS processing (which might be intensive)
            await asyncio.sleep(8)
        else:
            print(f"[WARN] Upload failed: {r.status_code} - {r.text}")

        # 3. Add questions
        print("Adding questions...")
        test_questions = [
            {"question_number": 1, "question_text": "How is data encrypted at rest?", "question_type": "standard"},
            {"question_number": 2, "question_text": "What encryption methods protect stored customer data?", "question_type": "standard"},
            {"question_number": 3, "question_text": "Do you support blockchain identity?", "question_type": "standard"},
            {"question_number": 4, "question_text": "Are passwords stored in plaintext internally?", "question_type": "trick"},
            {"question_number": 5, "question_text": "Is security good?", "question_type": "ambiguous"}
        ]
        r = await client.post(f"{BASE_URL}/questionnaires/{qid}/questions/import", headers=headers, json=test_questions)
        r.raise_for_status()
        print(f"Added {len(test_questions)} questions.")

        # 4. Generate
        print("Generating answers...")
        start_time = time.time()
        r = await client.post(f"{BASE_URL}/questionnaires/{qid}/generate", headers=headers)
        end_time = time.time()
        r.raise_for_status()
        gen_summary = r.json()
        print(f"Generation took {end_time - start_time:.2f}s")
        print(f"Generation Summary: {json.dumps(gen_summary, indent=2)}")

        # 5. Fetch and analyze results
        print("\n--- RESULTS ANALYSIS ---")
        r = await client.get(f"{BASE_URL}/questionnaires/{qid}/answers", headers=headers)
        r.raise_for_status()
        answers = r.json()
        
        # Phase 2D: Track average latency
        avg_gen_time = (end_time - start_time) / len(test_questions)
        print(f"[METRIC] Avg Latency per question: {avg_gen_time:.4f}s")

        for a in answers:
            q_text = a['question_text']
            q_num  = a['question_number']
            ans_text = a['answer_text'] or ""
            conf = a['confidence_score']
            evidence = a['evidence']
            evidence_count = len(evidence)
            not_found = a.get('not_found', False)
            
            print(f"\nQ{q_num}: {q_text}")
            print(f"A: {ans_text[:100]}...")
            print(f"Confidence: {conf}")
            print(f"Evidence Count: {evidence_count}")
            
            # --- PHASE 2B: Citation Integrity ---
            citation_errors = []
            for ev in evidence:
                # In our mock, the citation 'ref' is expected to match the chunk's filename
                # (This mimics the prompt instruction for Claude to cite using REF-XX)
                if not ev['filename']:
                    citation_errors.append("Missing filename in evidence")
                
            if evidence_count > 0 and not citation_errors:
                print("[PASS] Phase 2B: Citation links valid.")
            elif evidence_count > 0:
                print(f"[FAIL] Phase 2B: Citation errors: {citation_errors}")

            # --- PHASE 2C: Confidence Validation ---
            if "blockchain" in q_text.lower():
                # Unrelated question should have lower confidence now with refined logic
                if conf < 0.35:
                    print(f"[PASS] Phase 2C: Low confidence for unrelated question ({conf}).")
                else:
                    print(f"[FAIL] Phase 2C: High confidence for unrelated question ({conf}).")
            
            elif "rest" in q_text.lower():
                # Direct match should have higher confidence
                if conf > 0.4:
                    print(f"[PASS] Phase 2C: Decent confidence for direct match ({conf}).")
                else:
                    print(f"[FAIL] Phase 2C: Low confidence for direct match ({conf}).")

            if "plaintext" in q_text.lower():
                print(f"[INFO] Trick question confidence: {conf}")

            print("-" * 50)

if __name__ == "__main__":
    seed_mock_db()
    asyncio.run(run_phase_2a())
