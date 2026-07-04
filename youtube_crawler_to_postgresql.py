import os
import psycopg2
from yt_dlp import YoutubeDL

# ==========================================
# 1. 連接 PostgreSQL
# ==========================================
DATABASE_URL = os.environ.get("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("找不到 DATABASE_URL 環境變數")

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# ==========================================
# 2. 從 cars 資料表取得 50 台熱銷車款名稱
# ==========================================
cur.execute("""
    SELECT car_name
    FROM cars
    ORDER BY ranking ASC
""")

cars = cur.fetchall()

# ==========================================
# 3. 設定 YouTube 資料取得工具
#    不下載影片，只取得搜尋結果資訊
# ==========================================
ydl_opts = {
    "quiet": True,
    "extract_flat": True,
    "skip_download": True
}

# ==========================================
# 4. 逐台車建立 YouTube 搜尋關鍵字
# ==========================================
with YoutubeDL(ydl_opts) as ydl:

    for car in cars:
        car_name = car[0]
        keyword = f"{car_name} 試駕"

        print(f"正在從 YouTube 搜尋：{keyword}")

        # ==================================
        # 5. 從 YouTube 搜尋前 5 筆結果
        #    這裡是外部資料取得的核心程式碼
        # ==================================
        search_query = f"ytsearch5:{keyword}"

        result = ydl.extract_info(
            search_query,
            download=False
        )

        # ==================================
        # 6. 解析 YouTube 搜尋結果
        #    取得影片標題與影片網址
        # ==================================
        for video in result.get("entries", []):

            title = video.get("title", "")
            video_id = video.get("url", "")

            if not title or not video_id:
                continue

            if not video_id.startswith("http"):
                link = (
                    "https://www.youtube.com/watch?v="
                    + video_id
                )
            else:
                link = video_id

            print("取得影片：", title)
            print("影片網址：", link)

            # ==============================
            # 7. 將外部取得的 YouTube 資料
            #    寫入 PostgreSQL videos 表
            # ==============================
            cur.execute("""
                INSERT INTO videos
                    (car_name, title, link)
                VALUES
                    (%s, %s, %s)
            """, (
                car_name,
                title,
                link
            ))

# ==========================================
# 8. 提交 SQL 寫入結果
# ==========================================
conn.commit()

cur.close()
conn.close()

print("YouTube 資料已寫入 PostgreSQL")