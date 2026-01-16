"""
Document Generator
Layer 4: The Dispatcher

Converts Markdown proposal drafts into formatted Microsoft Word documents.
"""

import os
import re
from datetime import datetime
from typing import List, Dict, Any

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

class ProposalDocGenerator:
    """
    Generates a formatted Word document from a Markdown proposal draft.
    """
    
    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _add_styled_heading(self, doc: Document, text: str, level: int):
        """Adds a heading with a specific style."""
        doc.add_heading(text, level=level)

    def _add_formatted_paragraph(self, doc: Document, markdown_text: str):
        """Adds a paragraph, applying bold/italic formatting and highlighting."""
        p = doc.add_paragraph()
        
        # Split text by markdown bold/italic/highlight patterns
        # Using a regex to find **bold**, *italic*, __bold__, _italic_ and [CLIENT INPUT NEEDED:...]
        parts = re.split(r'(\$*.*\$*|__.*?__|\$*.*\*_|\*.*\*|\[CLIENT INPUT NEEDED:[^\]]*\])', markdown_text)

        for part in parts:
            if not part:
                continue
            
            run = p.add_run()
            
            # Apply bold
            if (part.startswith('**') and part.endswith('**')) or \
               (part.startswith('__') and part.endswith('__')):
                run.text = part[2:-2]
                run.bold = True
            # Apply highlighting for CLIENT INPUT NEEDED
            elif part.startswith('[CLIENT INPUT NEEDED:'):
                run.text = part
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
                run.bold = True # Usually highlighted text is also bold for emphasis
            else:
                run.text = part
        
        # Handle lists (basic support)
        if markdown_text.startswith('- '):
            p.style = 'List Bullet'


    def _add_footer(self, doc: Document):
        """Adds a 'DRAFT - AUTO-GENERATED' footer to all sections."""
        for section in doc.sections:
            footer = section.footer
            footer_para = footer.paragraphs[0]
            footer_para.text = "DRAFT - AUTO-GENERATED"
            footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add page number field
            # See https://stackoverflow.com/questions/39669524/python-docx-add-page-number
            # Not strictly required but good practice for proposals
            # For simplicity, I'll omit dynamic page number for now, as it's complex and not explicitly requested.

    def create_proposal_doc(self, draft_content: str, opportunity: Dict[str, Any], client: Dict[str, Any]) -> str:
        """
        Convert markdown draft to formatted Word document.
        """
        doc = Document()
        
        # Set default font and size (optional, but good for consistency)
        doc.styles['Normal'].font.name = 'Calibri'
        doc.styles['Normal'].font.size = Pt(11)

        # Title Page
        title_paragraph = doc.add_paragraph()
        title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title_paragraph.add_run("DRAFT PROPOSAL")
        title_run.font.size = Pt(24)
        title_run.bold = True
        
        doc.add_paragraph("\n") # Spacer
        
        # Opportunity Title
        opp_title_para = doc.add_paragraph()
        opp_title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        opp_title_run = opp_title_para.add_run(opportunity.get('title', ''))
        opp_title_run.font.size = Pt(18)
        opp_title_run.bold = True

        doc.add_paragraph("\n") # Spacer

        # Prepared For
        prepared_for_para = doc.add_paragraph()
        prepared_for_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        prepared_for_para.add_run(f"Prepared for: {opportunity.get('agency', 'N/A')}")
        
        # Notice ID
        notice_id_para = doc.add_paragraph()
        notice_id_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        notice_id_para.add_run(f"Notice ID: {opportunity.get('noticeId', 'N/A')}")

        doc.add_paragraph("\n") # Spacer

        # Prepared By
        prepared_by_para = doc.add_paragraph()
        prepared_by_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        prepared_by_para.add_run(f"Prepared by: {client.get('company_name', 'N/A')}")

        # Generated Date
        generated_date_para = doc.add_paragraph()
        generated_date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        generated_date_para.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d')}")
        
        doc.add_page_break() # End Title Page

        # Table of Contents Placeholder
        toc_heading = doc.add_heading("Table of Contents", level=1)
        toc_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph("Table of Contents will be generated here upon finalization. Please update fields in Word.")
        doc.add_page_break()

        # Process Markdown Content
        # The draft_content format from drafter.py starts with general info, then "---" then sections.
        # We need to skip the initial general info that's already on the title page.
        sections = draft_content.split('---')
        
        # Skip the very first section as it contains the main title and metadata
        for i, section_text in enumerate(sections):
            if i == 0: continue # Skip the header block already handled on the title page
            
            section_text = section_text.strip()
            if not section_text:
                continue

            lines = section_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith("## "):
                    self._add_styled_heading(doc, line.replace("## ", ""), level=1)
                elif line.startswith("### "):
                    self._add_styled_heading(doc, line.replace("### ", ""), level=2)
                elif line: # Any other non-empty line is a paragraph (with inline formatting)
                    self._add_formatted_paragraph(doc, line)
            
            doc.add_page_break() # Page break after each major section

        # Add footer to all sections
        self._add_footer(doc)

        # Save document
        filename = f"DRAFT_{opportunity.get('noticeId', 'UNKNOWN')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        file_path = os.path.join(self.output_dir, filename)
        doc.save(file_path)
        return file_path


def test_document_generator():
    """Test the Proposal Document Generator"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Document Generator Test")
    print("=" * 60)
    
    # Sample Mock Data
    sample_draft_markdown = """
# PROPOSAL DRAFT
## Cloud Migration Services
### Prepared for: Department of Transportation
### Notice ID: DOT-2025-CLOUD-001

---

## EXECUTIVE SUMMARY
This is an **executive summary** for the _Cloud Migration Services_ opportunity.
SkyHigh Cloud Solutions is uniquely positioned due to its **proprietary migration accelerator tool**.
[CLIENT INPUT NEEDED: Provide specific success metrics from past migrations.]
We aim for a **seamless transition**.

---

## TECHNICAL APPROACH
### Understanding of Requirements
The client needs AWS migration expertise. Our team has **deep knowledge** of AWS GovCloud.

### Technical Solution
Our proposed solution involves a multi-phase approach leveraging **AWS Migration Hub**.
[CLIENT INPUT NEEDED: Specific details on network architecture diagram.]

- Phase 1: Assessment and Planning
- Phase 2: Migration Execution
- Phase 3: Optimization and Handover

---

## MANAGEMENT APPROACH
### Program Management Methodology
We follow an Agile methodology with daily stand-ups and bi-weekly sprints.

### Key Personnel
Our team includes a **certified AWS Solutions Architect**.
[CLIENT INPUT NEEDED: Resume for the Lead Architect.]

---

## PAST PERFORMANCE
SkyHigh Cloud Solutions has a **proven track record** in cloud migrations.
We successfully migrated the Navy ERP system to AWS GovCloud in 2023.
[CLIENT INPUT NEEDED: Contract number and POC for Navy ERP migration.]

---

## NEXT STEPS FOR FINALIZATION
[Checklist of items to complete]
- Review all sections marked [CLIENT INPUT NEEDED].
- Verify Technical Solution alignment.
- Add specific contract numbers.

---

*This draft was auto-generated and requires human review before submission.*
"""

    mock_opportunity = {
        "title": "Cloud Migration Services for DOT",
        "agency": "Department of Transportation",
        "noticeId": "DOT-2025-CLOUD-001"
    }
    
    mock_client = {
        "company_name": "SkyHigh Cloud Solutions"
    }

    generator = ProposalDocGenerator()
    
    try:
        docx_file_path = generator.create_proposal_doc(sample_draft_markdown, mock_opportunity, mock_client)
        print(f"\n✅ Successfully generated Word document: {docx_file_path}")
    except Exception as e:
        print(f"\n❌ Document generation failed: {e}")

if __name__ == "__main__":
    test_document_generator()
