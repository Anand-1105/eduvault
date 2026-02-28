import os
import time
import requests
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text

# Base configuration
BASE_URL = "http://0.0.0.0:8000"
DB_URL = "postgresql+asyncpg://postgres:password@db:5432/postgres"

print("====================================")
print("  EDUVAULT QA END-TO-END AUTOMATION ")
print("====================================\n")

token = "eyJhbGciOiJFUzI1NiIsImtpZCI6IjBhMDY5YTFjLTM1ZjAtNDAxYy1iYTAxLTFhYjAxOTU2NmE2OSIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJodHRwczovL2VjcmVhdmp4d2pranJ4ZWxlcW93LnN1cGFib3J0LmNvbS9hdXRoL3YxIiwic3ViIjoiOTdlNTBmNDYtNTVmYS00MTM0LWFlNmMtODY1ZDgxYTVlMTc2IiwiYXVkIjoiYXV0aGVudGljYXRlZCIsImV4cCI6MTc3MTUxMjU3MywiaWF0IjoxNzcxNTA4OTczLCJlbWFpbCI6ImFuYW5kMDF0c0BnbWFpbC5jb20iLCJwaG9uZSI6IiIsImFwcF9tZXRhZGF0YSI6eyJwcm92aWRlciI6ImVtYWlsIiwicHJvdmlkZXJzIjpbImVtYWlsIl19LCJ1c2VyX21ldGFkYXRhIjp7ImVtYWlsIjoiYW5hbmQwMXRzQGdtYWlsLmNvbSIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJmdWxsX25hbWUiOiJBbmFuZCBTaW5naCIsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwicm9sZSI6ImNhbmRpZGF0ZSIsInN1YiI6Ijk3ZTUwZjQ2LTU1ZmEtNDEzNC1hZTZjLTg2NWQ4MWE1ZTE3NiJ9LCJyb2xlIjoiYXV0aGVudGljYXRlZCIsImFhbCI6ImFhbDEiLCJhbXIiOlt7Im1ldGhvZCI6InBhc3N3b3JkIiwidGltZXN0YW1wIjoxNzcxNDk0MzQxfV0sInNlc3Npb25faWQiOiI5ODRmMGFiNy04MWI3LTQ0OTctYTA4MC1hNWU1NzVhMTJkNTAiLCJpc19hbm9ueW1vdXMiOmZhbHNlfQ.kg8rOHEmwRNSx1VwAgo-2eB0rBOuO43iDvNsShCqhK7y3sa6wML9iIH86S_hqr_H1QDMyjdzRDI2csiMFyJntQ"

# Fast Local PostgreSQL seeder using psycopg2 directly
import psycopg2

def seed_mock_db():
    print("🔄 Seeding Mock User directly to local Postgres DB...")
    # Use 'db' host since we are inside the same compose network
    conn_str = "host=db port=5432 dbname=postgres user=postgres password=password"
    try:
        conn = psycopg2.connect(conn_str)
        conn.autocommit = True
        cur = conn.cursor()
        
        # Insert Mock Organization
        org_id = "00000000-0000-0000-0000-000000000001"
        cur.execute("""
            INSERT INTO organizations (id, name, subscription_tier)
            VALUES (%s, 'Test Org', 'enterprise')
            ON CONFLICT (id) DO NOTHING;
        """, (org_id,))

        # Insert Mock User mapping to the Org
        user_id = "97e50f46-55fa-4134-ae6c-865d81a5e176"
        cur.execute("""
            INSERT INTO users (id, email, org_id, full_name, role)
            VALUES (%s, 'anand01ts@gmail.com', %s, 'Anand Singh', 'admin')
            ON CONFLICT (id) DO NOTHING;
        """, (user_id, org_id))
        
        print("✅ Mock DB successfully seeded.")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Failed to seed Mock DB natively: {e}")

# Inject the user before triggering QA endpoints
seed_mock_db()

def print_step(msg):
    print(f"🔄 {msg}...")


headers = {"Authorization": f"Bearer {token}"}

# --- PHASE 1: Backend & DB Health ---
print("--- PHASE 1: Backend & DB Health ---")

print_step("Testing /health endpoint")
r = requests.get(f"{BASE_URL}/health")
assert r.status_code == 200, f"Health check failed! Status {r.status_code}"
print("✅ Health check passed. Backend is running.")

print_step("Verifying Org Context via /questionnaires")
r = requests.get(f"{BASE_URL}/questionnaires", headers=headers)
assert r.status_code == 200, f"Unexpected Questionnaire response: {r.status_code} - {r.text}"
print("✅ Successfully hit authenticated route.")
print("\nPHASE 1 COMPLETE.\n")


# --- PHASE 2: Pipeline Integration ---
print("--- PHASE 2: End-to-End Pipeline Check ---")

print_step("Creating a blank questionnaire")
payload = {
    "title": "QA Automation Test",
    "vendor_name": "Test Vendor",
    "due_date": "2026-12-31T00:00:00Z"
}
r = requests.post(f"{BASE_URL}/questionnaires", headers=headers, json=payload)
if r.status_code != 200:
    print(f"❌ Failed to create questionnaire. Status {r.status_code}: {r.text}")
    print("⚠️  AUTOMATION PAUSED at Phase 2.")
    exit(1)

q_id = r.json().get("id")
print(f"✅ Questionnaire created. ID: {q_id}")

print("\nPHASE 2 COMPLETE. (RAG Generation tests will be split due to context length).")
