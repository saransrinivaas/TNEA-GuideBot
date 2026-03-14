from pypdf import PdfReader
reader = PdfReader('Information_About_Colleges.pdf')
matches = []
for i, page in enumerate(reader.pages):
    text = page.extract_text()
    if 'Sri Krishna' in text:
        matches.append(f"Page {i+1}:\n{text}")
with open('krishna_pdf_search.txt', 'w', encoding='utf-8') as f:
    f.write('\n\n---\n\n'.join(matches))
print(f"Found {len(matches)} matches")
