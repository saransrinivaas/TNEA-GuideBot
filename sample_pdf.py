from pdf_parser import extract_college_info
import json

def sample_pdf():
    # Only extract first 20 pages for sampling
    full_content = extract_college_info("Information_About_Colleges.pdf")
    sample = full_content[:20]
    
    with open("pdf_sample.json", "w", encoding="utf-8") as f:
        json.dump(sample, f, indent=4)
    print(f"Extracted {len(sample)} pages to pdf_sample.json")

if __name__ == "__main__":
    sample_pdf()
