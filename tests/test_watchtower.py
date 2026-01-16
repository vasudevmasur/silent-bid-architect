import pytest
import os
import csv
from watchtower.bulk_scraper import SAMBulkWatchtower

@pytest.fixture
def temp_csv_path():
    """Create a temporary CSV file with mock opportunity data."""
    path = "tests/temp_opportunities.csv"
    os.makedirs("tests", exist_ok=True)
    
    # Mock data with SAM.gov CSV headers
    rows = [
        {
            'NoticeId': '12345',
            'Title': 'Cybersecurity Assessment',
            'Department/Ind.Agency': 'Department of Defense',
            'NaicsCode': '541512',
            'ResponseDeadLine': '2026-12-31',
            'Active': 'Yes',
            'Description': 'Require cybersecurity RMF support and cloud security.'
        },
        {
            'NoticeId': '67890',
            'Title': 'Janitorial Services',
            'Department/Ind.Agency': 'GSA',
            'NaicsCode': '561720', # Janitorial
            'ResponseDeadLine': '2026-12-31',
            'Active': 'Yes',
            'Description': 'Cleaning services for building A.'
        },
        {
            'NoticeId': '11111',
            'Title': 'IT Support Services',
            'Department/Ind.Agency': 'Navy',
            'NaicsCode': '541519',
            'ResponseDeadLine': '2020-01-01', # Expired
            'Active': 'No',
            'Description': 'Help desk support.'
        }
    ]
    
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        
    yield path
    
    # Cleanup
    if os.path.exists(path):
        os.remove(path)

def test_csv_loading(temp_csv_path):
    """Test loading data from CSV."""
    wt = SAMBulkWatchtower()
    opps = wt.load_csv(temp_csv_path)
    assert len(opps) == 3
    assert opps[0]['Title'] == 'Cybersecurity Assessment'

def test_naics_filtering(temp_csv_path):
    """Test filtering by target NAICS codes."""
    wt = SAMBulkWatchtower()
    opps = wt.load_csv(temp_csv_path)
    
    filtered = wt.filter_by_naics(opps)
    
    # Should keep cybersecurity (541512) and IT support (541519)
    # Should drop Janitorial (561720)
    assert len(filtered) == 2
    naics = [o['NaicsCode'] for o in filtered]
    assert '541512' in naics
    assert '561720' not in naics

def test_active_filtering(temp_csv_path):
    """Test filtering for active opportunities."""
    wt = SAMBulkWatchtower()
    opps = wt.load_csv(temp_csv_path)
    
    filtered = wt.filter_active_only(opps)
    assert len(filtered) == 2 # 2 Yes, 1 No

def test_keyword_scoring(temp_csv_path):
    """Test keyword scoring logic."""
    wt = SAMBulkWatchtower()
    opps = wt.load_csv(temp_csv_path)
    
    # Pre-filter for the test
    opps = wt.filter_by_naics(opps)
    
    scored = wt.score_opportunities(opps)
    
    # Cybersecurity opp should have a score
    cyber_opp = next(o for o in scored if o['NoticeId'] == '12345')
    assert cyber_opp['match_score'] >= 1
    assert 'cybersecurity' in cyber_opp['matched_keywords'] or 'cloud' in cyber_opp['matched_keywords']

def test_normalization(temp_csv_path):
    """Test that CSV rows are correctly normalized to standard keys."""
    wt = SAMBulkWatchtower()
    raw_opp = {
        'NoticeId': 'TEST-123',
        'Title': 'Test Title',
        'Department/Ind.Agency': 'Test Agency',
        'NaicsCode': '541512'
    }
    
    normalized = wt.normalize_opportunity(raw_opp)
    
    assert normalized['notice_id'] == 'TEST-123'
    assert normalized['title'] == 'Test Title'
    assert normalized['agency'] == 'Test Agency'
    assert normalized['naics'] == '541512'
