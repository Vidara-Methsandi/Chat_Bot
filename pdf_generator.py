from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
from typing import List, Tuple
import os

class PDFGenerator:
    def __init__(self):
        """Styles of PDF generator """
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  
        )
        
    def generate_shopping_list(self, items: List[Tuple[str, str]], filename: str = None) -> str:
        """Generate a PDF shopping list with items and shelf locations."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"shopping_list_{timestamp}.pdf"
        
        # Check if the filename ends with .pdf
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        # Creating the document
        doc = SimpleDocTemplate(filename, pagesize=letter,
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Container for the 'Flowable' objects
        story = []
        
        # title of the pdf
        title = Paragraph("Your Supermarket Shopping List", self.title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Adding timestamp
        timestamp_text = f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        timestamp_para = Paragraph(timestamp_text, self.styles['Normal'])
        story.append(timestamp_para)
        story.append(Spacer(1, 20))
        
        if not items:
            no_items_text = "No items found in your request."
            story.append(Paragraph(no_items_text, self.styles['Normal']))
        else:
            # Create table data
            table_data = [['Item', 'Shelf Location']]  # Header
            for item, shelf in items:
                table_data.append([item.title(), shelf])
            
            # Creating table
            table = Table(table_data, colWidths=[3*inch, 2*inch])
            
            # style of the table
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
            
            # Add summary to the pdf
            summary_text = f"Total items: {len(items)}"
            story.append(Paragraph(summary_text, self.styles['Normal']))
        
        # Add footer to the pdf
        story.append(Spacer(1, 30))
        footer_text = "Thank you for using our Supermarket Assistant Chatbot!"
        footer_para = Paragraph(footer_text, self.styles['Italic'])
        story.append(footer_para)
        
        # Build the PDF
        doc.build(story)
        
        return os.path.abspath(filename)