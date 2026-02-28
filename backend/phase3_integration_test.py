"""
Phase 3 Simplified Integration Test
Tests API integrations without full database setup
"""
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# Test results
results = []

def log(phase, test, status, details=""):
    symbol = "[PASS]" if status == "PASS" else "[FAIL]" if status == "FAIL" else "[SKIP]"
    results.append({"phase": phase, "test": test, "status": status, "details": details})
    print(f"{symbol} [{phase}] {test}: {status} {details}")

async def test_3b_embedding_api():
    """Test OpenAI embedding API for document ingestion"""
    print("\n" + "="*60)
    print("PHASE 3B: DOCUMENT INGESTION - EMBEDDING API")
    print("="*60)
    
    try:
        import openai
        client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        test_text = "All data at rest is encrypted using AES-256 encryption."
        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=test_text
        )
        
        embedding = response.data[0].embedding
        assert len(embedding) == 1536
        assert all(isinstance(x, float) for x in embedding[:5])
        
        log("3B", "OpenAI embedding generation", "PASS", 
            f"Generated {len(embedding)}-dim vector")
    except Exception as e:
        log("3B", "OpenAI embedding generation", "FAIL", str(e))

async def test_3c_llm_generation():
    """Test Claude API for answer generation"""
    print("\n" + "="*60)
    print("PHASE 3C: QUESTIONNAIRE FLOW - LLM GENERATION")
    print("="*60)
    
    try:
        import anthropic
        client = anthropic.AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        
        question = "Do you encrypt data at rest?"
        context = "All data at rest is encrypted using AES-256 encryption via AWS KMS."
        
        prompt = f"""You are a security compliance assistant. Answer this question based on the provided context.

Question: {question}

Context:
{context}

Provide a clear, professional answer. If the context doesn't contain relevant information, say "Not found in reference documents."

Answer:"""
        
        message = await client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        answer = message.content[0].text
        assert len(answer) > 10
        assert "encrypt" in answer.lower() or "aes" in answer.lower()
        
        log("3C", "Claude answer generation", "PASS", 
            f"Generated {len(answer)} char answer")
    except Exception as e:
        log("3C", "Claude answer generation", "FAIL", str(e))

async def test_3e_export_generation():
    """Test DOCX/PDF export generation"""
    print("\n" + "="*60)
    print("PHASE 3E: DATA EXPORT - FILE GENERATION")
    print("="*60)
    
    # Test DOCX
    try:
        from docx import Document
        from io import BytesIO
        
        doc = Document()
        doc.add_heading("Test Questionnaire", 0)
        doc.add_paragraph("Q1. Do you encrypt data at rest?")
        doc.add_paragraph("Yes, we use AES-256 encryption.")
        
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        docx_bytes = buffer.read()
        
        assert len(docx_bytes) > 1000
        assert docx_bytes[:4] == b'PK\x03\x04'
        
        log("3E", "DOCX generation", "PASS", 
            f"{len(docx_bytes)} bytes, valid ZIP signature")
    except Exception as e:
        log("3E", "DOCX generation", "FAIL", str(e))
    
    # Test PDF
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from io import BytesIO
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        
        story = [
            Paragraph("Test Questionnaire", styles['Title']),
            Paragraph("Q1. Do you encrypt data at rest?", styles['Normal']),
            Paragraph("Yes, we use AES-256 encryption.", styles['Normal']),
        ]
        
        doc.build(story)
        buffer.seek(0)
        pdf_bytes = buffer.read()
        
        assert len(pdf_bytes) > 1000
        assert pdf_bytes[:4] == b'%PDF'
        assert b'%%EOF' in pdf_bytes[-100:]
        
        log("3E", "PDF generation", "PASS", 
            f"{len(pdf_bytes)} bytes, valid PDF signature")
    except Exception as e:
        log("3E", "PDF generation", "FAIL", str(e))

async def test_3f_confidence_scoring():
    """Test confidence scoring logic"""
    print("\n" + "="*60)
    print("PHASE 3F: OBSERVABILITY - CONFIDENCE SCORING")
    print("="*60)
    
    try:
        # Simulate confidence calculation
        def calculate_confidence(similarity_scores, answer_length, citation_count):
            if not similarity_scores:
                return 0.0
            
            avg_similarity = sum(similarity_scores) / len(similarity_scores)
            length_factor = min(answer_length / 200, 1.0)
            citation_factor = min(citation_count / 3, 1.0)
            
            confidence = (
                avg_similarity * 0.5 +
                length_factor * 0.25 +
                citation_factor * 0.25
            )
            return round(confidence, 2)
        
        # Test cases
        test_cases = [
            ([0.95, 0.92, 0.88], 250, 3, "high"),
            ([0.65, 0.60], 150, 2, "medium"),
            ([0.35, 0.30], 80, 1, "low"),
            ([], 0, 0, "not_found"),
        ]
        
        for scores, length, citations, expected in test_cases:
            conf = calculate_confidence(scores, length, citations)
            
            if expected == "high":
                assert conf >= 0.80
            elif expected == "medium":
                assert 0.50 <= conf < 0.80
            elif expected == "low":
                assert 0 < conf < 0.50
            else:
                assert conf == 0.0
        
        log("3F", "Confidence scoring algorithm", "PASS", 
            f"All {len(test_cases)} test cases passed")
    except Exception as e:
        log("3F", "Confidence scoring algorithm", "FAIL", str(e))

def print_summary():
    """Print test summary"""
    print("\n" + "="*60)
    print("PHASE 3 INTEGRATION TEST SUMMARY")
    print("="*60)
    
    by_phase = {}
    for r in results:
        phase = r["phase"]
        if phase not in by_phase:
            by_phase[phase] = {"PASS": 0, "FAIL": 0, "SKIP": 0}
        by_phase[phase][r["status"]] += 1
    
    for phase in sorted(by_phase.keys()):
        stats = by_phase[phase]
        total = sum(stats.values())
        pass_rate = (stats["PASS"] / total * 100) if total else 0
        print(f"\n{phase}: {stats['PASS']}/{total} passed ({pass_rate:.0f}%)")
    
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    
    print(f"\n{'='*60}")
    print(f"OVERALL: {passed}/{total} passed ({passed/total*100:.0f}%)")
    print(f"Failed: {failed}")
    print(f"{'='*60}\n")

async def main():
    print("\n" + "="*70)
    print("PHASE 3: E2E INTEGRATION TESTS (API-FOCUSED)")
    print("="*70)
    print("\nTesting API integrations without full database setup")
    print("="*70 + "\n")
    
    await test_3b_embedding_api()
    await test_3c_llm_generation()
    await test_3e_export_generation()
    await test_3f_confidence_scoring()
    
    print_summary()

if __name__ == "__main__":
    asyncio.run(main())
