from pypdf import PdfReader
import re

def find_websites(pdf_path, pages_to_check=100):
    try:
        reader = PdfReader(pdf_path)
        url_pattern = re.compile(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+|www\.[-\w.]+\.[a-z]{2,}')
        
        results = []
        for i in range(min(pages_to_check, len(reader.pages))):
            text = reader.pages[i].extract_text()
            found = url_pattern.findall(text)
            if found:
                results.append({"page": i+1, "urls": found})
                
        return results
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    pdf = "Information_About_Colleges.pdf"
    websites = find_websites(pdf)
    if isinstance(websites, str):
        print(websites)
    else:
        for res in websites[:20]:
            print(f"Page {res['page']}: {res['urls']}")
