from flask import Flask, render_template, request
import psycopg2

app = Flask(__name__)

# ==========================
# PostgreSQL Database
# ==========================

DATABASE_URL = "postgresql://carreviewuser:C7MyGMlW9QF6w4BwAg3BQMz5STPn8qI8@dpg-d8p7j3jsq97s73fotfo0-a.ohio-postgres.render.com/carreview_kz9y"

# ==========================
# Database Functions
# ==========================

def get_connection():
    return psycopg2.connect(DATABASE_URL)


def get_cars():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            ranking,
            car_name,
            brand,
            car_type
        FROM cars
        ORDER BY ranking ASC;
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    cars = []

    for row in rows:
        cars.append({
            "ranking": row[0],
            "car_name": row[1],
            "brand": row[2],
            "car_type": row[3]
        })

    return cars


def get_videos(car_name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            title,
            link
        FROM videos
        WHERE car_name ILIKE %s
        ORDER BY id ASC;
    """, (f"%{car_name}%",))

    rows = cur.fetchall()

    cur.close()
    conn.close()

    videos = []

    for row in rows:
        videos.append({
            "title": row[0],
            "link": row[1]
        })

    return videos


# ==========================
# Home Page
# ==========================

@app.route("/")
def home():

    cars = get_cars()

    selected_brand = request.args.get("brand", "")

    brands = sorted(list(set([car["brand"] for car in cars])))

    if selected_brand != "":
        cars = [
            car
            for car in cars
            if car["brand"] == selected_brand
        ]

    return render_template(
        "index.html",
        cars=cars,
        brands=brands,
        selected_brand=selected_brand
    )
# ==========================
# Car Detail Page
# ==========================

def get_car_by_ranking(ranking):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            ranking,
            car_name,
            brand,
            car_type
        FROM cars
        WHERE ranking = %s;
    """, (ranking,))

    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        return None

    return {
        "ranking": row[0],
        "car_name": row[1],
        "brand": row[2],
        "car_type": row[3]
    }


@app.route("/car/<int:ranking>")
def car_detail(ranking):

    car = get_car_by_ranking(ranking)

    if car is None:
        return "<h2>找不到車輛資料</h2>"

    videos = get_videos(car["car_name"])

    # ===== AI 摘要（目前先用固定文字，可之後再升級） =====
    ai_summary = [
        "外觀設計具有品牌特色。",
        "適合一般家庭與日常通勤。",
        "建議觀看多部車評影片後再決定是否購買。"
    ]

    return render_template(
        "detail.html",
        car=car,
        videos=videos,
        ai_summary=ai_summary
    )


# ==========================
# Run Flask
# ==========================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )

