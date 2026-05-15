from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def generate_pdf():
    doc = SimpleDocTemplate("input_data/test_filing.pdf", pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # Cover Page
    elements.append(Paragraph("UNITED STATES SECURITIES AND EXCHANGE COMMISSION", styles['Title']))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("Exact name of registrant as specified in its charter:", styles['Normal']))
    elements.append(Paragraph("Test Company Inc.", styles['Heading2']))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("CENTRAL INDEX KEY: 0001234567", styles['Normal']))
    elements.append(Paragraph("For the fiscal year ended December 31, 2022", styles['Normal']))
    elements.append(PageBreak())

    # Multi-page Table (Page 1 of table)
    elements.append(Paragraph("Consolidated Balance Sheets", styles['Heading1']))
    data1 = [
        ["Assets", "2022", "2021"],
        ["Current Assets", "", ""],
        ["Cash", "100", "90"],
        ["Inventory", "50", "45"],
        ["Total Current Assets", "150", "135"],
    ]
    t1 = Table(data1)
    t1.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.grey),
                           ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
                           ('ALIGN',(0,0),(-1,-1),'CENTER'),
                           ('GRID', (0,0), (-1,-1), 1, colors.black)]))
    elements.append(t1)
    
    # Footnote
    elements.append(Spacer(1, 400)) # push to bottom
    elements.append(Paragraph("(1) This is a sample footnote explaining cash equivalents.", styles['Normal']))
    elements.append(PageBreak())

    # Multi-page Table (Page 2 of table) - Note this is a new table with same 3 columns
    data2 = [
        ["Liabilities", "2022", "2021"],
        ["Current Liabilities", "", ""],
        ["Accounts Payable", "30", "25"],
        ["Long Term Debt", "70", "80"],
        ["Total Liabilities", "100", "105"],
    ]
    t2 = Table(data2)
    t2.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.grey),
                           ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
                           ('ALIGN',(0,0),(-1,-1),'CENTER'),
                           ('GRID', (0,0), (-1,-1), 1, colors.black)]))
    elements.append(t2)
    
    # Another footnote
    elements.append(Spacer(1, 300))
    elements.append(Paragraph("Note 2: Long term debt details are in section 4.", styles['Normal']))

    doc.build(elements)

if __name__ == "__main__":
    generate_pdf()
