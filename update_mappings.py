from pypdf import PdfReader
import re
import json
import os

def extract_all_urls(pdf_path, output_json):
    reader = PdfReader(pdf_path)
    mapping = {}
    
    url_pattern = re.compile(r'https?://[^\s,]+|www\.[^\s,]+')
    
    # Heuristic for college name: Upper case lines followed by address
    # TNEA PDF usually lists college name in bold/upper case
    
    for page in reader.pages:
        text = page.extract_text()
        if not text: continue
        
        lines = text.split('\n')
        current_college = None
        
        for line in lines:
            line = line.strip()
            # Simple heuristic for college names in this specific PDF
            if len(re.findall(r'[A-Z]', line)) > 15 and len(line) < 120 and "UNIVERSITY" in line.upper() or "COLLEGE" in line.upper() or "INSTITUTE" in line.upper():
                current_college = line
            
            urls = url_pattern.findall(line)
            if urls and current_college:
                # Clean up URL
                url = urls[0].rstrip('.')
                if not url.startswith('http'):
                    url = 'http://' + url
                
                mapping[current_college] = url
                current_college = None
                
    # Merge with existing if any
    if os.path.exists(output_json):
        with open(output_json, "r", encoding="utf-8") as f:
            existing = json.load(f)
            existing.update(mapping)
            mapping = existing

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=4)
    
    print(f"Extracted {len(mapping)} college URLs.")

if __name__ == "__main__":
    extract_all_urls("Information_About_Colleges.pdf", os.path.join("data", "college_urls.json"))
