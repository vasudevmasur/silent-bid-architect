import pytest
import json
from unittest.mock import MagicMock
from brain.analyzer import RFPAnalyzer
from brain.matcher import ClientMatcher
from brain.drafter import ProposalDrafter

def test_analyzer_json_parsing(mock_anthropic):
    """Verify that the analyzer correctly parses JSON from the AI response."""
    analyzer = RFPAnalyzer()
    
    # Mock response with markdown code block
    mock_json = '{"opportunity_type": "RFP", "estimated_value": "$1M"}'
    mock_response_text = f"Here is the analysis:\n```json\n{mock_json}\n```"
    
    mock_anthropic.messages.create.return_value.content[0].text = mock_response_text
    
    result = analyzer.analyze_opportunity("Some RFP text")
    
    assert result["opportunity_type"] == "RFP"
    assert result["estimated_value"] == "$1M"

def test_matcher_threshold(mock_anthropic):
    """Verify the logic for recommending a bid based on score."""
    matcher = ClientMatcher(match_threshold=70)
    
    # Case 1: High score, BID recommendation -> Should Bid
    result_bid = {"match_score": 85, "recommendation": "BID"}
    assert matcher.should_bid(result_bid) is True
    
    # Case 2: Low score, BID recommendation (unlikely but possible output) -> Should Not Bid
    result_low_score = {"match_score": 50, "recommendation": "BID"}
    assert matcher.should_bid(result_low_score) is False
    
    # Case 3: High score, NO-BID recommendation -> Should Not Bid
    result_no_bid = {"match_score": 90, "recommendation": "NO-BID"}
    assert matcher.should_bid(result_no_bid) is False

def test_drafter_sections(mock_anthropic, sample_opportunity_data, sample_analysis_data, sample_client_data):
    """Verify that the drafter generates all required sections."""
    drafter = ProposalDrafter()
    
    # Mock the AI response to return a placeholder for each call
    mock_anthropic.messages.create.return_value.content[0].text = "Mocked Section Content"
    
    # Create a dummy match result
    match_result = {"strengths": [], "key_discriminators": []}
    client_context = "Client Context String"
    
    draft = drafter.compile_full_draft(
        sample_opportunity_data,
        sample_analysis_data,
        client_context,
        match_result
    )
    
    # Verify structure matches expectations
    assert "# PROPOSAL DRAFT" in draft
    assert "## EXECUTIVE SUMMARY" in draft
    assert "## TECHNICAL APPROACH" in draft
    assert "## MANAGEMENT APPROACH" in draft
    assert "## PAST PERFORMANCE" in draft
