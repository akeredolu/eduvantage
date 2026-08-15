-- ============================================================
-- EDUVANTAGE DATABASE INITIALIZATION
-- ============================================================

-- Platform control-plane schema
CREATE SCHEMA IF NOT EXISTS public;

-- Analytics schema
CREATE SCHEMA IF NOT EXISTS analytics;

-- Explicitly document the intended search path.
ALTER DATABASE eduvantage
SET search_path TO public;

-- Basic database comment
COMMENT ON DATABASE eduvantage
IS 'EduVantage multi-tenant education platform database';
