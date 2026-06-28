import pandas as pd
import psycopg2

DATABASE_URL = "postgresql://carreviewuser:C7MyGMlW9QF6w4BwAg3BQMz5STPn8qI8@dpg-d8p7j3jsq97s73fotfo0-a.ohio-postgres.render.com/carreview_kz9y"

df = pd.read_excel("台灣熱銷50款汽車排行榜.xlsx")

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

cur.execute("DELETE FROM cars;")

for _, row in df.iterrows():
    car_name = row["品牌與車型"]
    brand = car_name.split()[0]

    cur.execute("""
        INSERT INTO cars (ranking, car_name, brand, car_type)
        VALUES (%s, %s, %s, %s)
    """, (
        int(row["排名"]),
        car_name,
        brand,
        row["車款類型"]
    ))

conn.commit()
cur.close()
conn.close()

print("50 台車資料匯入完成")