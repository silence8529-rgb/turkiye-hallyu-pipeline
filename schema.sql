-- schema.sql
-- 튀르키예 한류 데이터 파이프라인 DB 스키마
-- SQLite 기준 (PostgreSQL 이전 가능)
-- 생성일: 2026-06-01

-- ─────────────────────────────────────────
-- 1. YouTube 영상 데이터 테이블
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS youtube_videos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id      TEXT    NOT NULL UNIQUE,   -- YouTube 영상 고유 ID
    title         TEXT    NOT NULL,          -- 영상 제목
    channel_name  TEXT,                      -- 채널명
    published_at  TEXT,                      -- 영상 게시일 (ISO 8601)
    view_count    INTEGER DEFAULT 0,         -- 조회수
    like_count    INTEGER DEFAULT 0,         -- 좋아요 수
    comment_count INTEGER DEFAULT 0,         -- 댓글 수
    collected_at  TEXT    NOT NULL           -- 데이터 수집 시각
);

-- 조회수 기준 빠른 정렬을 위한 인덱스
CREATE INDEX IF NOT EXISTS idx_youtube_view_count
    ON youtube_videos(view_count DESC);

-- 수집 시각 기준 최신 데이터 조회용 인덱스
CREATE INDEX IF NOT EXISTS idx_youtube_collected_at
    ON youtube_videos(collected_at DESC);


-- ─────────────────────────────────────────
-- 2. Google Trends 시간별 관심도 테이블
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS trends_interest (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword      TEXT NOT NULL,   -- 검색 키워드 (예: kpop, k-drama)
    date         TEXT NOT NULL,   -- 날짜 (YYYY-MM-DD)
    interest     INTEGER,         -- 관심도 지수 (0~100)
    geo          TEXT DEFAULT 'TR', -- 지역 코드 (TR = 튀르키예)
    collected_at TEXT NOT NULL,   -- 데이터 수집 시각
    UNIQUE(keyword, date, geo)    -- 동일 키워드+날짜+지역 중복 방지
);

-- 키워드별 시계열 조회를 위한 인덱스
CREATE INDEX IF NOT EXISTS idx_trends_keyword_date
    ON trends_interest(keyword, date);


-- ─────────────────────────────────────────
-- 3. Google Trends 연관 검색어 테이블
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS trends_related (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    base_keyword   TEXT NOT NULL,  -- 기준 키워드
    related_query  TEXT NOT NULL,  -- 연관 검색어
    value          INTEGER,        -- 관심도 값 또는 상승률(%)
    query_type     TEXT,           -- 'rising' (급상승) 또는 'top' (상위)
    collected_at   TEXT NOT NULL,  -- 데이터 수집 시각
    UNIQUE(base_keyword, related_query, collected_at)
);


-- ─────────────────────────────────────────
-- 4. 수집 로그 테이블 (실행 이력 관리)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS collection_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    script_name TEXT NOT NULL,   -- 실행된 스크립트명 (예: collect_youtube.py)
    status      TEXT NOT NULL,   -- 'success' 또는 'error'
    records_count INTEGER DEFAULT 0, -- 수집된 레코드 수
    message     TEXT,            -- 오류 메시지 또는 비고
    executed_at TEXT NOT NULL    -- 실행 시각
);
