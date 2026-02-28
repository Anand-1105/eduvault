import re

print("\n3️⃣ Document Ingestion Test")

mock_content = "Acme Corp uses AES-256 to encrypt all tenant data at rest. \n§3.1 Encryption at Rest\nAll databases are encrypted using AWS KMS. Keys are rotated every 90 days. We follow FIPS 140-2 guidelines for cryptographic modules."
print("File name: test_policy.txt")
print("File type: .txt")
print(f"Extracted text length: {len(mock_content)} characters")

# Mocking chunk_text from ingest.py which targets 512 tokens. 
# Here we will just split by sentences to simulate chunks for the short demo.
chunks = mock_content.split("\n")
chunk_dicts = []
for i, c in enumerate(chunks):
    match = re.search(r"§\s*\d+(\.\d+)*", c)
    ref = match.group(0).replace(" ", "") if match else None
    chunk_dicts.append({
        "chunk_index": i,
        "chunk_text": c.strip(),
        "token_count": len(c.split()),
        "section_ref": ref
    })

print(f"Number of chunks created: {len(chunk_dicts)}")
if chunk_dicts:
    c = chunk_dicts[1] if len(chunk_dicts) > 1 else chunk_dicts[0]
    print("\nExample chunk text:")
    print(c["chunk_text"])
    print(f"Section ref inferred: {c.get('section_ref')}")
