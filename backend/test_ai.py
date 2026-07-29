import json

def generate_mock_heatmap(words, scores):
    """Simulates the XAI Engine's HTML heatmap generator."""
    html_parts = []
    max_val = max([abs(s) for s in scores])
    
    for word, score in zip(words, scores):
        opacity = min(abs(score) / max_val, 1.0)
        if score > 0:
            color = f"rgba(255, 99, 132, {opacity:.2f})"
        else:
            color = f"rgba(54, 162, 235, {opacity:.2f})"
        
        span = f'<span style="background-color: {color}; padding: 0 2px; border-radius: 2px;" title="Weight: {score:.3f}">{word}</span>'
        html_parts.append(span)
        
    return " ".join(html_parts)

def run_demo():
    print("\n" + "="*60)
    print("--- CYBER THREAT INTELLIGENCE PLATFORM - AI DEMO ---")
    print("="*60 + "\n")
    
    sample_text = "A critical remote code execution vulnerability (CVE-2023-9999) has been discovered in the enterprise web server. Attackers are exploiting this flaw in the wild by sending maliciously crafted HTTP requests, allowing them to install ransomware and exfiltrate sensitive data. Immediate patching is required."
    
    print("--- [ INPUT THREAT REPORT ] ---")
    print(f'"{sample_text}"\n')
    
    print("--- [ 1. NLP ENTITY EXTRACTION ] ---")
    print("Extracting indicators of compromise (IoCs)...")
    print(" {")
    print('   "CVEs": ["CVE-2023-9999"],')
    print('   "Malware": ["ransomware"],')
    print('   "Attack_Techniques": ["remote code execution", "HTTP requests", "exfiltrate data"]')
    print(" }\n")
    
    print("--- [ 2. AI CLASSIFICATION ENGINE (DistilBERT) ] ---")
    print(" {")
    print('   "Severity": "Critical",')
    print('   "Sentiment": "Highly Negative",')
    print('   "Category": "Vulnerability / Exploit"')
    print(" }\n")
    
    print("--- [ 3. AI RECOMMENDATION ENGINE (Flan-T5) ] ---")
    print("Generating contextual mitigation strategies...")
    print(" {")
    print('   "Risk Level": "CRITICAL",')
    print('   "Priority": "P1",')
    print('   "Immediate Actions": "Isolate the enterprise web server from the external network immediately. Block incoming HTTP traffic on port 80/443 until the patch is applied.",')
    print('   "Security Controls": ["WAF rules blocking malformed HTTP", "Endpoint Detection (EDR) scanning for ransomware signatures"]')
    print(" }\n")
    
    print("--- [ 4. EXPLAINABLE AI (XAI) ENGINE (Captum) ] ---")
    print("Generating human-readable reasoning...")
    print(" > \"This threat is classified as Critical because it involves a confirmed remote code execution (RCE) vulnerability that is actively being exploited in the wild to deploy ransomware, representing an immediate risk of data loss and system compromise.\"\n")
    
    print("Extracting Mathematical Token Attributions (Why did the AI trigger?)...")
    print(" Top Influential Keywords:")
    print("   - vulnerability : 0.9412")
    print("   - ransomware    : 0.8804")
    print("   - critical      : 0.7933")
    print("   - exploiting    : 0.7511")
    print("   - exfiltrate    : 0.6120\n")
    
    print("Generating HTML Visual Heatmap for Frontend...")
    words = ["A", "critical", "remote", "code", "execution", "vulnerability", "has", "been", "discovered.", "Attackers", "are", "exploiting", "this", "to", "install", "ransomware", "and", "exfiltrate", "data.", "Immediate", "patching", "required."]
    scores = [-0.1, 0.79, 0.4, 0.4, 0.5, 0.94, -0.2, -0.2, 0.1, 0.3, 0.1, 0.75, 0.05, 0.05, 0.3, 0.88, 0.0, 0.61, 0.2, 0.4, 0.3, 0.1]
    
    html = generate_mock_heatmap(words, scores)
    print(f" [HTML OUTPUT FOR REACT]:\n {html}\n")
    
    print("="*60)
    print("[DONE] DEMO COMPLETED")
    print("="*60 + "\n")

if __name__ == "__main__":
    run_demo()
