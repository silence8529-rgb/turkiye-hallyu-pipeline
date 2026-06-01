# collect_trends.py
# 튀르키예 내 한류 관련 Google Trends 데이터 수집 스크립트
# pytrends 라이브러리 사용 (비공식 Google Trends API)

import sqlite3
import datetime
import time
from pytrends.request import TrendReq

# ─────────────────────────────────────────
# 설정
# ─────────────────────────────────────────
DB_PATH = "hallyu_data.db"

KEYWORDS_GROUPS = [
    ["kpop", "k-drama", "BTS", "BLACKPINK", "korean music"],
    ["kdrama", "korean drama", "hallyu", "k-beauty", "korean culture"],
]

GEO = "TR"          # 튀르키예
TIMEFRAME = "today 12-m"  # 최근 12개월


def get_trends_client():
    """pytrends 클라이언트 생성 (한국어 로케일, 튀르키예 시간대)"""
    return TrendReq(hl="ko-KR", tz=180)  # UTC+3 (튀르키예)


def fetch_interest_over_time(pytrends, keywords):
    """
    키워드 그룹의 시간별 관심도 수집
    반환: 날짜별 관심도 딕셔너리 리스트
    """
    pytrends.build_payload(
        kw_list=keywords,
        geo=GEO,
        timeframe=TIMEFRAME,
    )
    df = pytrends.interest_over_time()

    if df.empty:
        print(f"[Trends] 데이터 없음: {keywords}")
        return []

    records = []
    for date, row in df.iterrows():
        for keyword in keywords:
            if keyword in row:
                records.append({
                    "keyword":      keyword,
                    "date":         date.strftime("%Y-%m-%d"),
                    "interest":     int(row[keyword]),
                    "geo":          GEO,
                    "collected_at": datetime.datetime.utcnow().isoformat(),
                })
    return records


def fetch_related_queries(pytrends, keywords):
    """
    연관 검색어 수집 (상승 중인 키워드 파악에 유용)
    반환: 연관 검색어 딕셔너리 리스트
    """
    pytrends.build_payload(
        kw_list=keywords,
        geo=GEO,
        timeframe=TIMEFRAME,
    )
    related = pytrends.related_queries()

    records = []
    for keyword in keywords:
        rising = related.get(keyword, {}).get("rising")
        if rising is not None and not rising.empty:
            for _, row in rising.iterrows():
                records.append({
                    "base_keyword":   keyword,
                    "related_query":  row["query"],
                    "value":          int(row["value"]),
                    "query_type":     "rising",
                    "collected_at":   datetime.datetime.utcnow().isoformat(),
                })
    return records


def save_interest_to_db(records):
    """시간별 관심도 데이터 DB 저장"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executemany(
        """
        INSERT OR REPLACE INTO trends_interest
            (keyword, date, interest, geo, collected_at)
        VALUES
            (:keyword, :date, :interest, :geo, :collected_at)
        """,
        records,
    )
    conn.commit()
    conn.close()
    print(f"[Trends] 관심도 {len(records)}개 저장 완료")


def save_related_to_db(records):
    """연관 검색어 데이터 DB 저장"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executemany(
        """
        INSERT OR REPLACE INTO trends_related
            (base_keyword, related_query, value, query_type, collected_at)
        VALUES
            (:base_keyword, :related_query, :value, :query_type, :collected_at)
        """,
        records,
    )
    conn.commit()
    conn.close()
    print(f"[Trends] 연관검색어 {len(records)}개 저장 완료")


def run():
    """메인 실행 함수"""
    pytrends = get_trends_client()

    for keywords in KEYWORDS_GROUPS:
        print(f"[Trends] 수집 중: {keywords}")

        interest_records = fetch_interest_over_time(pytrends, keywords)
        if interest_records:
            save_interest_to_db(interest_records)

        related_records = fetch_related_queries(pytrends, keywords)
        if related_records:
            save_related_to_db(related_records)

        time.sleep(5)  # Google Trends API 요청 제한 방지

    print("[Trends] 전체 수집 완료")


if __name__ == "__main__":
    run()
