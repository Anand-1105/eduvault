import os
from tempfile import NamedTemporaryFile

# -- Env 
os.environ["APP_ENV"] = "development"
os.environ["SECRET_KEY"] = "mock"
os.environ["SUPABASE_URL"] = "https://mock.supabase.co"
os.environ["SUPABASE_ANON_KEY"] = "mock"
os.environ["SUPABASE_SERVICE_ROLE_KEY"] = "mock"
os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:password@localhost:5432/postgres"

os.environ["ANTHROPIC_API_KEY"] = "sk-ant-dummy"
os.environ["OPENAI_API_KEY"] = "sk-dummy"

from app.services.ingest import extract_text_from_txt, chunk_text

print("\n3️⃣ Document Ingestion Test")

mock_content = "Acme Corp uses AES-256 to encrypt all tenant data at rest. \n§3.1 Encryption at Rest\nAll databases are encrypted using AWS KMS. Keys are rotated every 90 days. We follow FIPS 140-2 guidelines for cryptographic modules.".encode("utf-8")

with NamedTemporaryFile(suffix=".txt", delete=False) as f:
    f.write(mock_content)
    tmp_path = f.name

print(f"File name: {os.path.basename(tmp_path)}")
print("File type: .txt")

try:
    with open(tmp_path, "rb") as f:
        bytes_data = f.read()

    extracted = extract_text_from_txt(bytes_data)
    print(f"Extracted text length: {len(extracted)} characters")
    
    chunks = chunk_text(extracted)
    print(f"Number of chunks created: {len(chunks)}")
    
    if chunks:
        c = chunks[0]
        print("\nExample chunk text:")
        print(c["chunk_text"])
        print(f"Section ref inferred: {c.get('section_ref')}")

finally:
    os.remove(tmp_path)
