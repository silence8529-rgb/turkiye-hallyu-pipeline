# collect_youtube.py
# 튀르키예 내 K팝/K드라마 관련 YouTube 데이터 수집 스크립트
# YouTube Data API v3 사용

import os
import sqlite3
import datetime
from googleapiclient.discovery import build

# ─────────────────────────────────────────
# 설정
# ─────────────────────────────────────────
API_KEY = os.environ.get("YOUTUBE_API_KEY")  # 환경변수에서 API 키 읽기
DB_PATH = "hallyu_data.db"

SEARCH_KEYWORDS = [
    "kpop türkiye",
    "k-drama türkiye",
    "한류 터키",
    "BTS türkiye",
    "korean drama turkey",
    "kpop turkey 2025",
]

MAX_RESULTS = 50  # 키워드당 최대 수집 영상 수


def get_youtube_client():
    """YouTube API 클라이언트 생성"""
    return build("youtube", "v3", developerKey=API_KEY)


def search_videos(youtube, keyword):
    """
    키워드로 YouTube 영상 검색
    반환: 영상 ID 리스트
    """
    request = youtube.search().list(
        part="snippet",
        q=keyword,
        type="video",
        regionCode="TR",          # 튀르키예 지역 기준
        relevanceLanguage="tr",   # 튀르키예어 우선
        maxResults=MAX_RESULTS,
        order="viewCount",
    )
    response = request.execute()
    video_ids = [item["id"]["videoId"] for item in response.get("items", [])]
    return video_ids


def get_video_stats(youtube, video_ids):
    """
    영상 ID 리스트로 상세 통계 수집
    반환: 영상별 통계 딕셔너리 리스트
    """
    request = youtube.videos().list(
        part="snippet,statistics",
        id=",".join(video_ids),
    )
    response = request.execute()

    results = []
    for item in response.get("items", []):
        snippet = item["snippet"]
        stats = item.get("statistics", {})
        results.append({
            "video_id":      item["id"],
            "title":         snippet.get("title", ""),
            "channel_name":  snippet.get("channelTitle", ""),
            "published_at":  snippet.get("publishedAt", ""),
            "view_count":    int(stats.get("viewCount", 0)),
            "like_count":    int(stats.get("likeCount", 0)),
            "comment_count": int(stats.get("commentCount", 0)),
            "collected_at":  datetime.datetime.utcnow().isoformat(),
        })
    return results


def save_to_db(records):
    """
    수집한 데이터를 SQLite DB에 저장
    중복 video_id는 최신 데이터로 업데이트
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executemany(
        """
        INSERT INTO youtube_videos
            (video_id, title, channel_name, published_at,
             view_count, like_count, comment_count, collected_at)
        VALUES
            (:video_id, :title, :channel_name, :published_at,
             :view_count, :like_count, :comment_count, :collected_at)
        ON CONFLICT(video_id) DO UPDATE SET
            view_count    = excluded.view_count,
            like_count    = excluded.like_count,
            comment_count = excluded.comment_count,
            collected_at  = excluded.collected_at
        """,
        records,
    )
    conn.commit()
    conn.close()
    print(f"[YouTube] {len(records)}개 저장 완료")


def run():
    """메인 실행 함수"""
    youtube = get_youtube_client()
    all_records = []

    for keyword in SEARCH_KEYWORDS:
        print(f"[YouTube] 키워드 수집 중: {keyword}")
        video_ids = search_videos(youtube, keyword)
        if video_ids:
            stats = get_video_stats(youtube, video_ids)
            all_records.extend(stats)

    save_to_db(all_records)
    print(f"[YouTube] 총 {len(all_records)}개 영상 데이터 수집 완료")


if __name__ == "__main__":
    run()
