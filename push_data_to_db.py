import json
import sqlite3
connection = sqlite3.connect("day2securin.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE Menu2 (
    id INTEGER PRIMARY KEY,
    cusine TEXT,
    title TEXT,
    rating REAL,
    prep_time TEXT,
    cook_time TEXT,
    total_time TEXT,
    description TEXT,
    nutrients TEXT,
    serves TEXT,
    calories INTEGER
)
""")
json_file_path = "US_recipes_null.json"
with open(json_file_path, 'r') as file:
    data = json.load(file)
    for i in range(len(data)):
        entry = data[str(i)]
        nutrients = entry.get("nutrients", {})
        calories = None

        if nutrients and "calories" in nutrients and nutrients["calories"]:
            try:
                calories = int(nutrients["calories"].replace(" kcal", "").strip())
            except ValueError:
                calories = None

        cursor.execute("""
            INSERT INTO Menu2 (
                id, cusine, title, rating, prep_time, cook_time,
                total_time, description, nutrients, serves, calories
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            i,
            entry.get("cusine"),
            entry.get("title"),
            entry.get("rating"),
            entry.get("prep_time"),
            entry.get("cook_time"),
            entry.get("total_time"),
            entry.get("description"),
            json.dumps(nutrients),
            entry.get("serves"),
            calories
        ))

connection.commit()
connection.close()
print("JSON pushed!")
