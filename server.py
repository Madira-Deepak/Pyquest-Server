from flask import Flask, request, jsonify
import sqlite3, os

app = Flask(__name__)
DB = "leaderboard.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                total_points INTEGER DEFAULT 0,
                level1_points INTEGER DEFAULT 0,
                level2_points INTEGER DEFAULT 0,
                level3_points INTEGER DEFAULT 0,
                levels_completed INTEGER DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/api/submit-score", methods=["POST"])
def submit_score():
    data = request.json
    with sqlite3.connect(DB) as con:
        con.execute("""
            INSERT INTO scores (name, email, total_points, level1_points, level2_points, level3_points, levels_completed)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(email) DO UPDATE SET
                name=excluded.name,
                total_points=excluded.total_points,
                level1_points=excluded.level1_points,
                level2_points=excluded.level2_points,
                level3_points=excluded.level3_points,
                levels_completed=excluded.levels_completed,
                updated_at=CURRENT_TIMESTAMP
        """, (data["name"], data["email"], data["total_points"],
              data["level1_points"], data["level2_points"],
              data["level3_points"], data["levels_completed"]))
    return jsonify({"success": True, "message": "Score saved"})

@app.route("/api/leaderboard", methods=["GET"])
def leaderboard():
    with sqlite3.connect(DB) as con:
        rows = con.execute("""
            SELECT name, email, total_points, level1_points, level2_points,
                   level3_points, levels_completed
            FROM scores ORDER BY total_points DESC LIMIT 50
        """).fetchall()
    entries = [
        {"rank": i+1, "name": r[0], "email": r[1], "total_points": r[2],
         "level1_points": r[3], "level2_points": r[4],
         "level3_points": r[5], "levels_completed": r[6]}
        for i, r in enumerate(rows)
    ]
    return jsonify({"success": True, "leaderboard": entries})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)