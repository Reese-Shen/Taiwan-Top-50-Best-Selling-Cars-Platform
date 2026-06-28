import psycopg2
from yt_dlp import YoutubeDL

DATABASE_URL = "postgresql://carreviewuser:C7MyGMlW9QF6w4BwAg3BQMz5STPn8qI8@dpg-d8p7j3jsq97s73fotfo0-a.ohio-postgres.render.com/carreview_kz9y"

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# 讀取 50 台車
cur.execute("""
    SELECT car_name
    FROM cars
    ORDER BY ranking ASC
""")

cars = cur.fetchall()

# 清空舊影片資料
cur.execute("DELETE FROM videos;")

ydl_opts = {
    "quiet": True,
    "extract_flat": True,
    "skip_download": True
}

with YoutubeDL(ydl_opts) as ydl:
    for car in cars:
        car_name = car[0]
        keyword = car_name + " 試駕"

        print("=" * 50)
        print("搜尋：", keyword)

        search_query = f"ytsearch5:{keyword}"
        result = ydl.extract_info(search_query, download=False)

        for video in result["entries"]:
            title = video.get("title", "")
            video_id = video.get("url", "")

            if video_id and not video_id.startswith("http"):
                link = "https://www.youtube.com/watch?v=" + video_id
            else:
                link = video_id

            cur.execute("""
                INSERT INTO videos (car_name, title, link)
                VALUES (%s, %s, %s)
            """, (
                car_name,
                title,
                link
            ))

        print(car_name, "匯入完成")

conn.commit()

cur.close()
conn.close()

print("=" * 50)
print("50 台車 YouTube 車評影片匯入完成")