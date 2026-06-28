import psycopg2

DATABASE_URL = "postgresql://carreviewuser:C7MyGMlW9QF6w4BwAg3BQMz5STPn8qI8@dpg-d8p7j3jsq97s73fotfo0-a.ohio-postgres.render.com/carreview_kz9y"

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS cars (
    id SERIAL PRIMARY KEY,
    ranking INTEGER,
    car_name TEXT,
    brand TEXT,
    car_type TEXT
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    car_name TEXT,
    title TEXT,
    link TEXT
);
""")

conn.commit()
cur.close()
conn.close()

print("cars 與 videos 資料表建立完成")