"""
Phase 3 UI Component Validation
Validates frontend components for phases 3B-3F
"""
import re
from pathlib import Path

class UIValidator:
    def __init__(self):
        self.frontend_dir = Path(__file__).parent.parent / "frontend" / "src"
        self.results = []
    
    def log(self, phase: str, component: str, status: str, details: str = ""):
        symbol = "[PASS]" if status == "PASS" else "[FAIL]" if status == "FAIL" else "[WARN]"
        self.results.append({
            "phase": phase, "component": component, 
            "status": status, "details": details
        })
        print(f"{symbol} [{phase}] {component}: {status} {details}")
    
    def validate_3b_documents_ui(self):
        """Validate Phase 3B: Document upload UI components"""
        print("\n" + "="*60)
        print("PHASE 3B: DOCUMENT INGESTION UI VALIDATION")
        print("="*60)
        
        doc_page = self.frontend_dir / "pages" / "Documents.jsx"
        
        if not doc_page.exists():
            self.log("3B", "Documents.jsx", "FAIL", "File not found")
            return
        
        content = doc_page.read_text()
        
        # Check upload status feedback
        checks = [
            ("Upload zone", r"(drag|drop|upload)", "Drag-drop upload UI"),
            ("Status indicator", r"embedding_status", "Embedding status tracking"),
            ("Processing state", r"(processing|done|pending)", "Status states"),
            ("Progress feedback", r"(Loader|Spinner|animate-spin)", "Loading indicators"),
            ("Chunk count", r"chunk_count", "Vector sync confirmation"),
        ]
        
        for name, pattern, desc in checks:
            if re.search(pattern, content, re.IGNORECASE):
                self.log("3B", name, "PASS", desc)
            else:
                self.log("3B", name, "FAIL", f"Missing: {desc}")
    
    def validate_3c_review_ui(self):
        """Validate Phase 3C: Questionnaire review UI"""
        print("\n" + "="*60)
        print("PHASE 3C: QUESTIONNAIRE FLOW UI VALIDATION")
        print("="*60)
        
        review_page = self.frontend_dir / "pages" / "ReviewPage.jsx"
        evidence_panel = self.frontend_dir / "components" / "EvidencePanel.jsx"
        
        if not review_page.exists():
            self.log("3C", "ReviewPage.jsx", "FAIL", "File not found")
            return
        
        review_content = review_page.read_text()
        
        # Check generate trigger
        checks = [
            ("Generate button", r"(generate|Generate)", "Answer generation trigger"),
            ("Answer display", r"answer_text", "Answer rendering"),
            ("Confidence badge", r"confidence", "Confidence scoring"),
            ("Question list", r"question", "Question iteration"),
        ]
        
        for name, pattern, desc in checks:
            if re.search(pattern, review_content, re.IGNORECASE):
                self.log("3C", name, "PASS", desc)
            else:
                self.log("3C", name, "FAIL", f"Missing: {desc}")
        
        # Check citation panel
        if evidence_panel.exists():
            ev_content = evidence_panel.read_text()
            
            ev_checks = [
                ("Citation display", r"evidence|citation", "Citation rendering"),
                ("Source reference", r"filename|document", "Source document refs"),
                ("Similarity score", r"similarity|score", "Relevance scoring"),
                ("Expandable UI", r"(expand|collapse|open)", "Interactive citations"),
            ]
            
            for name, pattern, desc in ev_checks:
                if re.search(pattern, ev_content, re.IGNORECASE):
                    self.log("3C", name, "PASS", desc)
                else:
                    self.log("3C", name, "FAIL", f"Missing: {desc}")
        else:
            self.log("3C", "EvidencePanel.jsx", "FAIL", "Component not found")
    
    def validate_3d_editing_ui(self):
        """Validate Phase 3D: Human editing UI"""
        print("\n" + "="*60)
        print("PHASE 3D: HUMAN-IN-THE-LOOP UI VALIDATION")
        print("="*60)
        
        review_page = self.frontend_dir / "pages" / "ReviewPage.jsx"
        
        if not review_page.exists():
            self.log("3D", "ReviewPage.jsx", "FAIL", "File not found")
            return
        
        content = review_page.read_text()
        
        checks = [
            ("Edit button", r"(edit|Edit|pencil)", "Edit trigger"),
            ("Save action", r"(save|Save)", "Edit persistence"),
            ("Text editor", r"textarea|input", "Edit interface"),
            ("Version history", r"(version|history|History)", "Version tracking"),
            ("Human edited flag", r"human_edited", "Edit attribution"),
        ]
        
        for name, pattern, desc in checks:
            if re.search(pattern, content, re.IGNORECASE):
                self.log("3D", name, "PASS", desc)
            else:
                self.log("3D", name, "FAIL", f"Missing: {desc}")
    
    def validate_3e_export_ui(self):
        """Validate Phase 3E: Export UI"""
        print("\n" + "="*60)
        print("PHASE 3E: DATA EXPORT UI VALIDATION")
        print("="*60)
        
        review_page = self.frontend_dir / "pages" / "ReviewPage.jsx"
        
        if not review_page.exists():
            self.log("3E", "ReviewPage.jsx", "FAIL", "File not found")
            return
        
        content = review_page.read_text()
        
        checks = [
            ("Export button", r"(export|Export|download|Download)", "Export trigger"),
            ("Format selection", r"(docx|pdf|csv)", "Format options"),
        ]
        
        for name, pattern, desc in checks:
            if re.search(pattern, content, re.IGNORECASE):
                self.log("3E", name, "PASS", desc)
            else:
                self.log("3E", name, "WARN", f"Optional: {desc}")
    
    def validate_3f_observability_ui(self):
        """Validate Phase 3F: Observability UI"""
        print("\n" + "="*60)
        print("PHASE 3F: OBSERVABILITY UI VALIDATION")
        print("="*60)
        
        review_page = self.frontend_dir / "pages" / "ReviewPage.jsx"
        confidence_badge = self.frontend_dir / "components" / "ConfidenceBadge.jsx"
        
        if not review_page.exists():
            self.log("3F", "ReviewPage.jsx", "FAIL", "File not found")
            return
        
        review_content = review_page.read_text()
        
        checks = [
            ("Coverage metric", r"coverage|answered|unanswered", "Coverage tracking"),
            ("Risk flagging", r"(risk|warning|alert)", "Risk indicators"),
            ("Status display", r"status", "Status visibility"),
        ]
        
        for name, pattern, desc in checks:
            if re.search(pattern, review_content, re.IGNORECASE):
                self.log("3F", name, "PASS", desc)
            else:
                self.log("3F", name, "FAIL", f"Missing: {desc}")
        
        # Check confidence badge component
        if confidence_badge.exists():
            badge_content = confidence_badge.read_text()
            
            badge_checks = [
                ("Confidence score", r"score|confidence", "Score display"),
                ("Color coding", r"(color|badge|green|red|amber)", "Visual indicators"),
                ("Tooltip", r"(tooltip|explanation)", "Detailed explanation"),
            ]
            
            for name, pattern, desc in badge_checks:
                if re.search(pattern, badge_content, re.IGNORECASE):
                    self.log("3F", name, "PASS", desc)
                else:
                    self.log("3F", name, "FAIL", f"Missing: {desc}")
        else:
            self.log("3F", "ConfidenceBadge.jsx", "FAIL", "Component not found")
    
    def print_summary(self):
        """Print validation summary"""
        print("\n" + "="*60)
        print("UI VALIDATION SUMMARY")
        print("="*60)
        
        by_phase = {}
        for r in self.results:
            phase = r["phase"]
            if phase not in by_phase:
                by_phase[phase] = {"PASS": 0, "FAIL": 0, "WARN": 0}
            by_phase[phase][r["status"]] += 1
        
        for phase in sorted(by_phase.keys()):
            stats = by_phase[phase]
            total = sum(stats.values())
            pass_rate = (stats["PASS"] / total * 100) if total else 0
            
            print(f"\n{phase}: {stats['PASS']}/{total} passed ({pass_rate:.0f}%)")
        
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASS")
        
        print(f"\n{'='*60}")
        print(f"OVERALL: {passed}/{total} checks passed ({passed/total*100:.0f}%)")
        print(f"{'='*60}\n")

def main():
    validator = UIValidator()
    
    validator.validate_3b_documents_ui()
    validator.validate_3c_review_ui()
    validator.validate_3d_editing_ui()
    validator.validate_3e_export_ui()
    validator.validate_3f_observability_ui()
    
    validator.print_summary()

if __name__ == "__main__":
    main()
