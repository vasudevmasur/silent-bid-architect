import pytest
import os
import shutil
from dispatcher.document_generator import ProposalDocGenerator
from dispatcher.email_sender import ProposalDispatcher

@pytest.fixture
def output_dir():
    """Create and cleanup a temporary output directory."""
    path = "tests/temp_outputs"
    os.makedirs(path, exist_ok=True)
    yield path
    shutil.rmtree(path)

def test_document_generation(output_dir, sample_opportunity_data, sample_client_data):
    """Verify that a .docx file is created from markdown."""
    generator = ProposalDocGenerator(output_dir=output_dir)
    
    markdown_content = """
# PROPOSAL DRAFT
## Title
---
## Section 1
Content 1
    """
    
    file_path = generator.create_proposal_doc(
        markdown_content,
        sample_opportunity_data,
        sample_client_data
    )
    
    assert os.path.exists(file_path)
    assert file_path.endswith(".docx")
    assert output_dir in file_path

def test_email_formatting(mock_resend, sample_client_data, sample_opportunity_data):
    """Verify that the email body is constructed correctly."""
    dispatcher = ProposalDispatcher()
    
    match_result = {
        "match_score": 88,
        "win_probability_estimate": "60%",
        "strengths": ["Item A"],
        "key_discriminators": ["Item B"],
        "gaps": []
    }
    
    # We can inspect the private method output or mock the send call and inspect args
    html_body = dispatcher._build_html_body(
        sample_client_data,
        sample_opportunity_data,
        match_result
    )
    
    assert "88/100" in html_body
    assert sample_opportunity_data["title"] in html_body
    assert "Item A" in html_body
