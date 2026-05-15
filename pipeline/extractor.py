import pdfplumber
import re

def extract_pdf_data(filepath):
    metadata = {
        'company_name': None,
        'cik': None,
        'fiscal_year_end': None
    }
    raw_tables = []
    footnotes = []

    with pdfplumber.open(filepath) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            
            if i < 5:
                # Metadata extraction (first few pages usually)
                if not metadata['cik']:
                    match = re.search(r'CIK.*?(\d{10})', text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'CENTRAL INDEX KEY.*?(\d{10})', text, re.IGNORECASE)
                    if match:
                        metadata['cik'] = match.group(1)
                
                if not metadata['fiscal_year_end']:
                    match = re.search(r'fiscal year ended[\s:]+([A-Za-z]+ \d{1,2}, \d{4})', text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'fiscal year ended(.*?)(?:\n|$)', text, re.IGNORECASE)
                    if match:
                        # Clean up
                        fye = match.group(1).strip()
                        # remove some trailing punctuation if exists
                        fye = re.sub(r'[\.,]$', '', fye)
                        metadata['fiscal_year_end'] = fye
                        
                if not metadata['company_name']:
                    # Look for "Exact name of registrant..."
                    match = re.search(r'Exact name of registrant[^\n]*\n([^\n]+)', text, re.IGNORECASE)
                    if match:
                        metadata['company_name'] = match.group(1).strip()
            
            # Table extraction
            page_tables = page.extract_tables()
            for t in page_tables:
                raw_tables.append({
                    'page_number': i + 1,
                    'data': t
                })
                
            # Footnote extraction
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                # Common footnote patterns: (1) text, [1] text, 1. text, Note 1: text
                if re.match(r'^(?:\(\d+\)|\[\d+\]|\d+\.)\s+', line) or line.lower().startswith('note '):
                    footnotes.append({
                        'page_number': i + 1,
                        'text': line
                    })

    return metadata, raw_tables, footnotes
