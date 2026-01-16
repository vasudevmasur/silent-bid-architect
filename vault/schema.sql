-- Silent Bid Architect Database Schema
-- Layer 2: The Vault

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Clients Table
-- Stores profiles of contractors who subscribe to the service
CREATE TABLE clients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name TEXT NOT NULL,
    contact_email TEXT NOT NULL UNIQUE,
    contact_name TEXT,
    
    -- Proposal Generation Context
    capability_statement TEXT, -- Core "About Us" and value proposition
    past_performance TEXT,     -- Summary of relevant past work
    key_personnel TEXT,        -- Bios of team members
    
    -- Filtering & Compliance
    certifications TEXT[] DEFAULT '{}', -- e.g. ['8(a)', 'SDVOSB', 'WOSB']
    naics_codes TEXT[] DEFAULT '{}',    -- Target NAICS codes
    cage_code TEXT,
    labor_rates JSONB DEFAULT '{}',     -- Rate card for pricing estimation
    
    -- Billing & Subscription
    stripe_customer_id TEXT,
    subscription_status TEXT DEFAULT 'trial' 
        CHECK (subscription_status IN ('trial', 'active', 'paused', 'cancelled')),
    trial_ends_at TIMESTAMP WITH TIME ZONE,
    
    -- Configuration
    max_proposals_per_day INTEGER DEFAULT 3,
    min_match_score INTEGER DEFAULT 70, -- Minimum alignment score (0-100) to trigger draft
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Opportunities Table
-- Stores scraped RFP data and tracks its lifecycle through the pipeline
CREATE TABLE opportunities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    notice_id TEXT NOT NULL UNIQUE, -- From SAM.gov noticeId
    
    -- Core Data
    title TEXT,
    agency TEXT,
    description TEXT,
    deadline TIMESTAMP WITH TIME ZONE,
    naics TEXT,
    set_aside TEXT,
    place_of_performance TEXT,
    
    -- Scoring (Watchtower Layer)
    match_score INTEGER, -- Initial raw keyword match count
    matched_keywords TEXT[],
    
    -- Lifecycle
    status TEXT DEFAULT 'pending' 
        CHECK (status IN ('pending', 'analyzed', 'matched', 'drafted', 'sent', 'archived', 'no_go')),
    
    -- Analysis & Processing (Brain Layer)
    analysis JSONB,       -- Structured extraction of requirements
    
    -- Matching (Orchestrator Layer)
    matched_client_id UUID REFERENCES clients(id),
    match_result JSONB,   -- Detailed scoring explanation for the specific client
    
    -- Output
    draft_content TEXT,   -- The generated proposal text
    raw_data JSONB,       -- Full original API response
    
    -- Timestamps
    fetched_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    analyzed_at TIMESTAMP WITH TIME ZONE,
    matched_at TIMESTAMP WITH TIME ZONE,
    drafted_at TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE
);

-- 3. Sent Proposals Table
-- Analytics on delivered proposals
CREATE TABLE sent_proposals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID REFERENCES clients(id) ON DELETE CASCADE,
    opportunity_id UUID REFERENCES opportunities(id) ON DELETE CASCADE,
    
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    email_id TEXT, -- Resend.com message ID for tracking
    
    -- Engagement Tracking
    opened_at TIMESTAMP WITH TIME ZONE,
    clicked_at TIMESTAMP WITH TIME ZONE,
    
    -- Outcome Tracking
    feedback TEXT, -- User feedback on the draft quality
    outcome TEXT DEFAULT 'pending' 
        CHECK (outcome IN ('pending', 'submitted', 'won', 'lost', 'no_bid')),
        
    UNIQUE(client_id, opportunity_id)
);

-- Indexes for Performance
CREATE INDEX idx_opportunities_status ON opportunities(status);
CREATE INDEX idx_opportunities_notice_id ON opportunities(notice_id);
CREATE INDEX idx_opportunities_deadline ON opportunities(deadline);
CREATE INDEX idx_clients_email ON clients(contact_email);
CREATE INDEX idx_clients_subscription ON clients(subscription_status);
CREATE INDEX idx_sent_proposals_client ON sent_proposals(client_id);

-- Trigger to update 'updated_at' timestamp
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_clients_modtime
    BEFORE UPDATE ON clients
    FOR EACH ROW
    EXECUTE FUNCTION update_modified_column();
