-- schema.sql
-- Turkiye Hallyu Data Pipeline DB Schema
-- SQLite (can migrate to PostgreSQL)
-- Created: 2026-06-01

-- ─────────────────────────────────────────
-- 1. YouTube Videos Table
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS youtube_videos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id      TEXT    NOT NULL UNIQUE,   -- YouTube video unique ID
    title         TEXT    NOT NULL,          -- Video title
    channel_name  TEXT,                      -- Channel name
    published_at  TEXT,                      -- Published date (ISO 8601)
    view_count    INTEGER DEFAULT 0,         -- View count
    like_count    INTEGER DEFAULT 0,         -- Like count
    comment_count INTEGER DEFAULT 0,         -- Comment count
    collected_at  TEXT    NOT NULL           -- Data collection timestamp
);

CREATE INDEX IF NOT EXISTS idx_youtube_view_count
    ON youtube_videos(view_count DESC);

CREATE INDEX IF NOT EXISTS idx_youtube_collected_at
    ON youtube_videos(collected_at DESC);


-- ─────────────────────────────────────────
-- 2. Google Trends Interest Over Time Table
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS trends_interest (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword      TEXT NOT NULL,   -- Search keyword (e.g. kpop, k-drama)
    date         TEXT NOT NULL,   -- Date (YYYY-MM-DD)
    interest     INTEGER,         -- Interest index (0~100)
    geo          TEXT DEFAULT 'TR', -- Region code (TR = Turkiye)
    collected_at TEXT NOT NULL,   -- Data collection timestamp
    UNIQUE(keyword, date, geo)
);

CREATE INDEX IF NOT EXISTS idx_trends_keyword_date
    ON trends_interest(keyword, date);


-- ─────────────────────────────────────────
-- 3. Google Trends Related Queries Table
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS trends_related (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    base_keyword   TEXT NOT NULL,  -- Base keyword
    related_query  TEXT NOT NULL,  -- Related search query
    value          INTEGER,        -- Interest value or rise rate (%)
    query_type     TEXT,           -- 'rising' or 'top'
    collected_at   TEXT NOT NULL,  -- Data collection timestamp
    UNIQUE(base_keyword, related_query, collected_at)
);


-- ─────────────────────────────────────────
-- 4. Collection Log Table
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS collection_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    script_name   TEXT NOT NULL,      -- Script name (e.g. collect_youtube.py)
    status        TEXT NOT NULL,      -- 'success' or 'error'
    records_count INTEGER DEFAULT 0,  -- Number of records collected
    message       TEXT,               -- Error message or notes
    executed_at   TEXT NOT NULL       -- Execution timestamp
);
