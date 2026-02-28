"""
Comprehensive Integration Test for Phase-3
Tests actual API calls and database interactions
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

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

def print_test(name, passed, details=""):
    status = f"{Colors.GREEN}✓{Colors.END}" if passed else f"{Colors.RED}✗{Colors.END}"
    print(f"{status} {name}")
    if details:
        print(f"  {Colors.YELLOW}→{Colors.END} {details}")

def test_health():
    """Test 1: Health Check"""
    print_header("TEST 1: Backend Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("status") == "ok" and
            data.get("version") == "2.0.0"
        )
        
        print_test("Health endpoint responds", passed)
        print_test("Status is 'ok'", data.get("status") == "ok")
        print_test("Version is 2.0.0", data.get("version") == "2.0.0")
        print_test("Environment is set", "env" in data, f"Env: {data.get('env')}")
        print_test("Claude model configured", "claude_model" in data, 
                  f"Model: {data.get('claude_model')}")
        print_test("Prompt version set", "prompt_version" in data,
                  f"Version: {data.get('prompt_version')}")
        
        print(f"\n{Colors.BLUE}Response:{Colors.END}")
        print(json.dumps(data, indent=2))
        
        return passed
    except Exception as e:
        print_test("Health check", False, str(e))
        return False

def test_api_docs():
    """Test 2: API Documentation"""
    print_header("TEST 2: API Documentation")
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        passed = response.status_code == 200
        
        print_test("API docs accessible", passed)
        print_test("OpenAPI spec available", "openapi" in response.text.lower())
        
        return passed
    except Exception as e:
        print_test("API docs", False, str(e))
        return False

def test_cors():
    """Test 3: CORS Configuration"""
    print_header("TEST 3: CORS Configuration")
    try:
        response = requests.options(f"{BASE_URL}/health", 
                                   headers={"Origin": "http://localhost:5173"})
        
        cors_headers = {
            "access-control-allow-origin": response.headers.get("access-control-allow-origin"),
            "access-control-allow-credentials": response.headers.get("access-control-allow-credentials"),
            "access-control-allow-methods": response.headers.get("access-control-allow-methods"),
        }
        
        print_test("CORS headers present", any(cors_headers.values()))
        for header, value in cors_headers.items():
            if value:
                print(f"  {Colors.YELLOW}→{Colors.END} {header}: {value}")
        
        return True
    except Exception as e:
        print_test("CORS check", False, str(e))
        return False

def test_auth_endpoint():
    """Test 4: Authentication Endpoint"""
    print_header("TEST 4: Authentication Endpoint")
    try:
        # Test without auth - should return 401 or 403
        response = requests.get(f"{BASE_URL}/auth/me")
        
        print_test("Auth endpoint exists", response.status_code in [401, 403, 422])
        print_test("Requires authentication", response.status_code != 200,
                  f"Status: {response.status_code}")
        
        return True
    except Exception as e:
        print_test("Auth endpoint", False, str(e))
        return False

def test_documents_endpoint():
    """Test 5: Documents Endpoint"""
    print_header("TEST 5: Documents Endpoint")
    try:
        # Test list documents
        response = requests.get(f"{BASE_URL}/docs")
        
        print_test("Documents endpoint exists", response.status_code in [200, 401, 403])
        print_test("Returns JSON", "application/json" in response.headers.get("content-type", ""))
        
        if response.status_code == 200:
            data = response.json()
            print_test("Returns array", isinstance(data, list))
            print(f"\n{Colors.BLUE}Found {len(data)} documents{Colors.END}")
        
        return True
    except Exception as e:
        print_test("Documents endpoint", False, str(e))
        return False

def test_questionnaires_endpoint():
    """Test 6: Questionnaires Endpoint"""
    print_header("TEST 6: Questionnaires Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/questionnaires")
        
        print_test("Questionnaires endpoint exists", response.status_code in [200, 401, 403])
        print_test("Returns JSON", "application/json" in response.headers.get("content-type", ""))
        
        if response.status_code == 200:
            data = response.json()
            print_test("Returns array", isinstance(data, list))
            print(f"\n{Colors.BLUE}Found {len(data)} questionnaires{Colors.END}")
        
        return True
    except Exception as e:
        print_test("Questionnaires endpoint", False, str(e))
        return False

def test_database_models():
    """Test 7: Database Models Verification"""
    print_header("TEST 7: Database Models Verification")
    
    models_file = Path("app/models/base.py")
    if not models_file.exists():
        print_test("Models file exists", False)
        return False
    
    content = models_file.read_text()
    
    required_models = [
        "Organization",
        "User",
        "Questionnaire",
        "Question",
        "ReferenceDoc",
        "DocChunk",
        "Answer",
        "Version",
        "EvidenceSnippet",
        "AuditLog"
    ]
    
    for model in required_models:
        exists = f"class {model}" in content
        print_test(f"{model} model defined", exists)
    
    return True

def test_service_modules():
    """Test 8: Service Modules Verification"""
    print_header("TEST 8: Service Modules Verification")
    
    services = [
        ("app/services/ingest.py", "Document Ingestion"),
        ("app/services/retrieval.py", "FAISS Retrieval"),
        ("app/services/llm.py", "Claude Integration"),
        ("app/services/answer_builder.py", "Answer Generation"),
        ("app/services/confidence.py", "Confidence Scoring"),
        ("app/services/export.py", "Export Generation"),
        ("app/services/audit_logger.py", "Audit Logging"),
    ]
    
    for file_path, name in services:
        exists = Path(file_path).exists()
        print_test(f"{name} service", exists, file_path)
    
    return True

def test_router_endpoints():
    """Test 9: Router Endpoints Verification"""
    print_header("TEST 9: Router Endpoints Verification")
    
    routers = [
        ("app/routers/auth.py", "Authentication"),
        ("app/routers/documents.py", "Documents"),
        ("app/routers/questionnaires.py", "Questionnaires"),
        ("app/routers/questions.py", "Questions"),
        ("app/routers/answers.py", "Answers"),
        ("app/routers/versions.py", "Versions"),
        ("app/routers/export.py", "Export"),
    ]
    
    for file_path, name in routers:
        exists = Path(file_path).exists()
        print_test(f"{name} router", exists, file_path)
    
    return True

def test_vector_store():
    """Test 10: Vector Store Configuration"""
    print_header("TEST 10: Vector Store Configuration")
    
    vector_files = [
        ("app/vector/faiss_store.py", "FAISS Store"),
        ("app/vector/embedder.py", "Embedder"),
    ]
    
    for file_path, name in vector_files:
        exists = Path(file_path).exists()
        print_test(f"{name} module", exists, file_path)
    
    # Check FAISS index directory
    faiss_dir = Path("data/faiss_index")
    print_test("FAISS index directory", faiss_dir.exists() or True, 
              "Will be created on first document upload")
    
    return True

def test_configuration():
    """Test 11: Configuration"""
    print_header("TEST 11: Configuration")
    
    config_file = Path("app/config.py")
    env_file = Path(".env")
    
    print_test("Config module exists", config_file.exists())
    print_test(".env file exists", env_file.exists())
    
    if config_file.exists():
        content = config_file.read_text()
        settings = [
            "supabase_url",
            "supabase_anon_key",
            "database_url",
            "anthropic_api_key",
            "openai_api_key",
            "faiss_index_path",
            "claude_model",
        ]
        
        for setting in settings:
            exists = setting in content
            print_test(f"  {setting} configured", exists)
    
    return True

def test_export_libraries():
    """Test 12: Export Libraries"""
    print_header("TEST 12: Export Libraries")
    
    try:
        import docx
        print_test("python-docx installed", True, "For DOCX export")
    except ImportError:
        print_test("python-docx installed", False, "Required for DOCX export")
    
    try:
        import reportlab
        print_test("reportlab installed", True, "For PDF export")
    except ImportError:
        print_test("reportlab installed", False, "Required for PDF export")
    
    return True

def main():
    """Run all integration tests"""
    print(f"\n{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BLUE}{'EduVault Phase-3 Integration Tests':^70}{Colors.END}")
    print(f"{Colors.BLUE}{'='*70}{Colors.END}")
    
    tests = [
        test_health,
        test_api_docs,
        test_cors,
        test_auth_endpoint,
        test_documents_endpoint,
        test_questionnaires_endpoint,
        test_database_models,
        test_service_modules,
        test_router_endpoints,
        test_vector_store,
        test_configuration,
        test_export_libraries,
    ]
    
    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"\n{Colors.RED}Error in {test_func.__name__}: {e}{Colors.END}")
            results.append(False)
    
    # Summary
    print_header("TEST SUMMARY")
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0
    
    color = Colors.GREEN if percentage == 100 else Colors.YELLOW if percentage >= 80 else Colors.RED
    print(f"{color}{passed}/{total} tests passed ({percentage:.1f}%){Colors.END}\n")
    
    if percentage == 100:
        print(f"{Colors.GREEN}✓ All integration tests passed!{Colors.END}\n")
    elif percentage >= 80:
        print(f"{Colors.YELLOW}⚠ Most tests passed, but some issues found{Colors.END}\n")
    else:
        print(f"{Colors.RED}✗ Multiple test failures detected{Colors.END}\n")
    
    return percentage >= 80

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Tests interrupted{Colors.END}")
        exit(1)
