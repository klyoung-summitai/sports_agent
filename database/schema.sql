-- Sports Stats Agent Database Schema
-- PostgreSQL schema for all application tables

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- User Profiles Table
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    preferred_sports TEXT[] DEFAULT '{}',
    preferred_teams TEXT[] DEFAULT '{}',
    timezone VARCHAR(50) DEFAULT 'UTC',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    
    CONSTRAINT username_length CHECK (LENGTH(username) >= 3)
);

CREATE INDEX idx_user_profiles_email ON user_profiles(email);
CREATE INDEX idx_user_profiles_username ON user_profiles(username);

-- Sessions Table
CREATE TABLE IF NOT EXISTS sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES user_profiles(user_id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_activity_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    total_tokens_used INTEGER DEFAULT 0,
    message_count INTEGER DEFAULT 0,
    
    CONSTRAINT positive_tokens CHECK (total_tokens_used >= 0),
    CONSTRAINT positive_messages CHECK (message_count >= 0)
);

CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_is_active ON sessions(is_active);
CREATE INDEX idx_sessions_last_activity ON sessions(last_activity_at DESC);

-- Conversational Memory Table
CREATE TABLE IF NOT EXISTS conversational_memory (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    message_id UUID NOT NULL UNIQUE,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    token_count INTEGER DEFAULT 0,
    
    CONSTRAINT valid_role CHECK (role IN ('user', 'assistant', 'system'))
);

CREATE INDEX idx_conversational_memory_session ON conversational_memory(session_id, timestamp);
CREATE INDEX idx_conversational_memory_message_id ON conversational_memory(message_id);

-- Workflow Memory Table
CREATE TABLE IF NOT EXISTS workflow_memory (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    key VARCHAR(255) NOT NULL,
    value TEXT NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB DEFAULT '{}',
    
    CONSTRAINT unique_session_key UNIQUE (session_id, key)
);

CREATE INDEX idx_workflow_memory_session ON workflow_memory(session_id);
CREATE INDEX idx_workflow_memory_entity_type ON workflow_memory(entity_type);
CREATE INDEX idx_workflow_memory_metadata ON workflow_memory USING GIN (metadata);

-- Episodic Memory Table
CREATE TABLE IF NOT EXISTS episodic_memory (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES user_profiles(user_id) ON DELETE CASCADE,
    summary TEXT NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    message_count INTEGER DEFAULT 0,
    key_entities TEXT[] DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    CONSTRAINT valid_time_range CHECK (end_time >= start_time)
);

CREATE INDEX idx_episodic_memory_user ON episodic_memory(user_id, end_time DESC);
CREATE INDEX idx_episodic_memory_session ON episodic_memory(session_id);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for user_profiles
CREATE TRIGGER update_user_profiles_updated_at
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Comments for documentation
COMMENT ON TABLE user_profiles IS 'User profile information and preferences';
COMMENT ON TABLE sessions IS 'User conversation sessions';
COMMENT ON TABLE conversational_memory IS 'Full message transcript for each session';
COMMENT ON TABLE workflow_memory IS 'Operational artifacts like entity mappings';
COMMENT ON TABLE episodic_memory IS 'Condensed summaries of past conversations';
