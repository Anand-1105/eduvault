import json
import argparse
import os

def generate_questions(count=200):
    topics = [
        "Data Encryption", "Access Control", "Incident Response", 
        "Network Security", "Physical Security", "Compliance & Audit",
        "Third-party Risk", "Disaster Recovery", "Vulnerability Management",
        "Employee Training", "Data Retention", "Privacy Policy"
    ]
    
    questions = []
    for i in range(1, count + 1):
        topic = topics[i % len(topics)]
        questions.append({
            "question_number": str(i),
            "question_text": f"How do you handle {topic} in your organization for system component {i}?",
            "requirement_ref": f"REQ-{1000 + i}"
        })
    return questions

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--output", type=str, default="test_data/questions_200.json")
    args = parser.parse_args()
    
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    questions = generate_questions(args.count)
    
    with open(args.output, 'w') as f:
        json.dump(questions, f, indent=2)
    
    print(f"Generated {len(questions)} questions in {args.output}")

if __name__ == "__main__":
    main()
