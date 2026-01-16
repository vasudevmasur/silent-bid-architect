import pytest
import json
import os
from unittest.mock import MagicMock, patch

# --- Fixtures for Sample Data ---

@pytest.fixture
def sample_opportunity_data():
    path = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_opportunity.json')
    with open(path, 'r') as f:
        return json.load(f)

@pytest.fixture
def sample_client_data():
    path = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_client.json')
    with open(path, 'r') as f:
        return json.load(f)

@pytest.fixture
def sample_analysis_data():
    path = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_analysis.json')
    with open(path, 'r') as f:
        return json.load(f)

@pytest.fixture
def sample_rfp_text():
    path = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_rfp_text.txt')
    with open(path, 'r') as f:
        return f.read()

# --- Mocks for External Services ---

@pytest.fixture
def mock_supabase():
    with patch('watchtower.job_queue.create_client') as mock_create, \
         patch('vault.client_manager.create_client') as mock_create_mgr:
        
        mock_client = MagicMock()
        mock_create.return_value = mock_client
        mock_create_mgr.return_value = mock_client
        
        # Setup common table mocks
        mock_client.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
        mock_client.table.return_value.insert.return_value.execute.return_value.data = [{"id": "mock_id"}]
        
        yield mock_client

@pytest.fixture
def mock_anthropic():
    with patch('anthropic.Anthropic') as mock_class:
        mock_client = MagicMock()
        mock_class.return_value = mock_client
        
        # Default mock response for messages.create
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="Mock AI Response")]
        mock_client.messages.create.return_value = mock_message
        
        yield mock_client

@pytest.fixture
def mock_sam_api():
    with patch('requests.get') as mock_get:
        yield mock_get

@pytest.fixture
def mock_resend():
    with patch('resend.Emails.send') as mock_send:
        mock_send.return_value = {"id": "mock_email_id"}
        yield mock_send

# --- Environment Variable Patching ---
@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch):
    monkeypatch.setenv("SAM_API_KEY", "mock_key")
    monkeypatch.setenv("SUPABASE_URL", "https://mock.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "mock_key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "mock_key")
    monkeypatch.setenv("RESEND_API_KEY", "mock_key")
    monkeypatch.setenv("FROM_EMAIL", "test@example.com")
