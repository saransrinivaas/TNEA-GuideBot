from pypdf import PdfReader
import re
import csv

def extract_urls(pdf_path, output_csv):
    reader = PdfReader(pdf_path)
    data = []
    
    # URL pattern
    url_pattern = re.compile(r'https?://[^\s,]+|www\.[^\s,]+')
    
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if not text:
            continue
            
        # Look for "Official Website" or "Website" followed by a URL
        # Also look for college names nearby.
        # This is a bit heuristic since we don't know the exact layout.
        
        lines = text.split('\n')
        current_college = None
        
        for line in lines:
            # Simple heuristic: lines with many uppercase letters might be college names
            if len(re.findall(r'[A-Z]', line)) > 10 and len(line) < 150:
                current_college = line.strip()
            
            urls = url_pattern.findall(line)
            if urls and current_college:
                data.append({
                    "College Name": current_college,
                    "Official Website URL": urls[0]
                })
                # Reset for next college to avoid duplicates if possible
                current_college = None
                
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["College Name", "Official Website URL"])
        writer.writeheader()
        writer.writerows(data)

if __name__ == "__main__":
    extract_urls("Information_About_Colleges.pdf", "extracted_colleges.csv")
    print("Extraction complete.")
