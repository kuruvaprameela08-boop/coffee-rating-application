import sqlite3
from flask import Flask, jsonify, render_template, abort

app = Flask(__name__)
DB = "coffee.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            votes INTEGER NOT NULL DEFAULT 0
        )
    """)
    coffees = ["Espresso", "Cappuccino", "Latte", "Cold Brew", "Mocha", "Filter Coffee"]
    conn.executemany("INSERT OR IGNORE INTO items (name) VALUES (?)", [(c,) for c in coffees])
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/items", methods=["GET"])
def get_items():
    conn = get_db()
    rows = conn.execute("SELECT id, name, votes FROM items ORDER BY votes DESC, name ASC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db()
    cur = conn.execute("UPDATE items SET votes = votes + 1 WHERE id = ?", (item_id,))
    conn.commit()
    
    if cur.rowcount == 0:
        conn.close()
        abort(404)
        
    row = conn.execute("SELECT id, name, votes FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return jsonify(dict(row))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)