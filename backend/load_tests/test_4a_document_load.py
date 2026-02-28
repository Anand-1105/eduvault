"""
Phase 4A: Large Document Load Testing
Tests document ingestion performance with large files
"""
import requests
import time
import json
import sys
from pathlib import Path
from datetime import datetime
import psutil
import os

BASE_URL = "http://127.0.0.1:8000"
AUTH_HEADERS = {"Authorization": "Bearer demo"}


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.CYAN}{text:^70}{Colors.END}")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}\n")

def get_memory_usage():
    """Get current memory usage in MB"""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def test_document_upload(file_path):
    """Test single document upload and measure performance"""
    file_path = Path(file_path)
    if not file_path.exists():
        print(f"[FAIL] File not found: {file_path}")
        return None
    
    file_size_mb = file_path.stat().st_size / 1024 / 1024
    print(f"\n{Colors.BLUE}Testing: {file_path.name} ({file_size_mb:.2f} MB){Colors.END}")
    
    # Measure upload time
    start_time = time.time()
    start_memory = get_memory_usage()
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'application/pdf')}
            data = {'doc_type': 'policy', 'version_label': 'load-test-v1'}
            
            response = requests.post(
                f"{BASE_URL}/docs/upload",
                files=files,
                data=data,
                headers=AUTH_HEADERS,
                timeout=300  # 5 minute timeout
            )
        
        upload_time = time.time() - start_time
        
        if response.status_code == 200:
            doc_data = response.json()
            doc_id = doc_data.get('id')
            
            print(f"  [OK] Upload successful")
            print(f"    Upload time: {upload_time:.2f}s")
            print(f"    Document ID: {doc_id}")
            
            # Wait for ingestion to complete
            print(f"  [WAIT] Waiting for ingestion...")
            ingestion_start = time.time()
            
            while True:
                status_response = requests.get(f"{BASE_URL}/docs/{doc_id}", headers=AUTH_HEADERS)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    embedding_status = status_data.get('embedding_status')
                    chunk_count = status_data.get('chunk_count', 0)
                    
                    if embedding_status == 'done':
                        ingestion_time = time.time() - ingestion_start
                        total_time = time.time() - start_time
                        end_memory = get_memory_usage()
                        memory_delta = end_memory - start_memory
                        
                        print(f"  [OK] Ingestion complete")
                        print(f"    Ingestion time: {ingestion_time:.2f}s")
                        print(f"    Total time: {total_time:.2f}s")
                        print(f"    Chunks created: {chunk_count}")
                        print(f"    Memory delta: {memory_delta:.2f} MB")
                        
                        return {
                            'file_name': file_path.name,
                            'file_size_mb': file_size_mb,
                            'upload_time': upload_time,
                            'ingestion_time': ingestion_time,
                            'total_time': total_time,
                            'chunk_count': chunk_count,
                            'memory_delta_mb': memory_delta,
                            'status': 'success',
                            'doc_id': doc_id
                        }
                    
                    elif embedding_status == 'error':
                        print(f"  [FAIL] Ingestion failed")
                        return {
                            'file_name': file_path.name,
                            'status': 'error',
                            'error': 'Ingestion failed'
                        }
                    
                    # Still processing
                    time.sleep(2)
                    
                    # Timeout after 5 minutes
                    if time.time() - ingestion_start > 300:
                        print(f"  [TIMEOUT] Ingestion timeout")
                        return {
                            'file_name': file_path.name,
                            'status': 'timeout',
                            'error': 'Ingestion timeout after 5 minutes'
                        }
                else:
                    print(f"  [FAIL] Failed to check status")
                    break
        
        else:
            print(f"  [FAIL] Upload failed: {response.status_code}")
            print(f"    Error: {response.text}")
            return {
                'file_name': file_path.name,
                'status': 'error',
                'error': response.text
            }
    
    except Exception as e:
        print(f"  [FAIL] Exception: {str(e)}")
        return {
            'file_name': file_path.name,
            'status': 'error',
            'error': str(e)
        }

def generate_test_pdf(size_mb, output_path):
    """Generate a test PDF of specified size"""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        c = canvas.Canvas(str(output_path), pagesize=letter)
        
        # Calculate pages needed
        # Rough estimate: 1 page with text ≈ 50KB
        pages_needed = int(size_mb * 1024 / 50)
        
        print(f"Generating {size_mb}MB PDF with ~{pages_needed} pages...")
        
        for page in range(pages_needed):
            c.drawString(100, 750, f"Load Test Document - Page {page + 1}")
            c.drawString(100, 730, f"This is a test document for load testing.")
            c.drawString(100, 710, f"File size target: {size_mb} MB")
            
            # Add more text to increase file size
            y = 690
            for i in range(50):
                c.drawString(100, y, f"Line {i}: Lorem ipsum dolor sit amet, consectetur adipiscing elit.")
                y -= 12
                if y < 50:
                    break
            
            c.showPage()
        
        c.save()
        
        actual_size = output_path.stat().st_size / 1024 / 1024
        print(f"  Generated: {output_path.name} ({actual_size:.2f} MB)")
        
        return str(output_path)
    
    except ImportError:
        print(f"{Colors.RED}Error: reportlab not installed. Run: pip install reportlab{Colors.END}")
        return None

def main():
    print_header("PHASE 4A: Large Document Load Testing")
    
    # Check if backend is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print(f"{Colors.RED}Backend is not healthy ({response.status_code}). Aborting.{Colors.END}")
            return
        print(f"[OK] Backend is healthy")
    except Exception as e:
        print(f"{Colors.RED}Backend is not running: {e}. Start with: docker-compose up{Colors.END}")
        return
    
    # Generate test PDFs if they don't exist
    test_sizes = [5, 10, 15, 20, 30]  # MB
    test_files = []
    
    print(f"\n{Colors.BLUE}Preparing test files...{Colors.END}")
    for size in test_sizes:
        file_path = f"test_data/pdfs/doc_{size}mb.pdf"
        if not Path(file_path).exists():
            generated = generate_test_pdf(size, file_path)
            if generated:
                test_files.append(generated)
        else:
            print(f"  Using existing: doc_{size}mb.pdf")
            test_files.append(file_path)
    
    if not test_files:
        print(f"{Colors.RED}No test files available{Colors.END}")
        return
    
    # Run tests
    results = []
    for file_path in test_files:
        result = test_document_upload(file_path)
        if result:
            results.append(result)
        time.sleep(2)  # Brief pause between uploads
    
    # Summary
    print_header("TEST SUMMARY")
    
    successful = [r for r in results if r.get('status') == 'success']
    failed = [r for r in results if r.get('status') != 'success']
    
    print(f"Total tests: {len(results)}")
    print(f"{Colors.GREEN}Successful: {len(successful)}{Colors.END}")
    print(f"{Colors.RED}Failed: {len(failed)}{Colors.END}")
    
    if successful:
        print(f"\n{Colors.BLUE}Performance Metrics:{Colors.END}")
        print(f"{'File':<20} {'Size':<10} {'Upload':<10} {'Ingest':<10} {'Total':<10} {'Chunks':<10}")
        print("-" * 70)
        for r in successful:
            print(f"{r['file_name']:<20} {r['file_size_mb']:<10.2f} "
                  f"{r['upload_time']:<10.2f} {r['ingestion_time']:<10.2f} "
                  f"{r['total_time']:<10.2f} {r['chunk_count']:<10}")
    
    # Save results
    output_file = Path("test_data/results/4a_results.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'results': results,
            'summary': {
                'total': len(results),
                'successful': len(successful),
                'failed': len(failed)
            }
        }, f, indent=2)
    
    print(f"\n{Colors.BLUE}Results saved to: {output_file}{Colors.END}")

if __name__ == "__main__":
    main()
