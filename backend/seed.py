import psycopg2

def seed_mock_db():
    print("🔄 Seeding Mock User directly to local Postgres DB...")
    conn_str = "host=db port=5432 dbname=postgres user=postgres password=password"
    try:
        conn = psycopg2.connect(conn_str)
        conn.autocommit = True
        cur = conn.cursor()
        
        # Insert Mock Organization
        org_id = "00000000-0000-0000-0000-000000000001"
        cur.execute("""
            INSERT INTO organizations (id, name, slug, plan, max_users, created_at)
            VALUES (%s, 'Test Org', 'test-org', 'pro', 5, NOW())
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

if __name__ == "__main__":
    seed_mock_db()
