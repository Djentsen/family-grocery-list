from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_NAME = "grocery.db"


def init_db():
    """Create the items table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity TEXT,
            added_by TEXT,
            bought INTEGER DEFAULT 0
        );
        """
    )
    conn.commit()
    conn.close()


def get_items():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, name, quantity, added_by, bought FROM items ORDER BY bought, id;")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_item(name, quantity, added_by):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO items (name, quantity, added_by) VALUES (?, ?, ?);",
        (name, quantity, added_by),
    )
    conn.commit()
    conn.close()


def toggle_item(item_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    # Flip bought 0 -> 1 or 1 -> 0
    cur.execute("UPDATE items SET bought = 1 - bought WHERE id = ?;", (item_id,))
    conn.commit()
    conn.close()


def delete_item(item_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id = ?;", (item_id,))
    conn.commit()
    conn.close()


TEMPLATE = """
<!doctype html>
<html>
<head>
    <title>Family Grocery List</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            margin: 0;
            padding: 1rem;
            background: #f5f5f5;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            background: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        h1 {
            text-align: center;
            margin-top: 0;
        }
        form {
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        input[type="text"] {
            padding: 0.5rem;
            border-radius: 6px;
            border: 1px solid #ccc;
            width: 100%;
        }
        button {
            padding: 0.5rem;
            border-radius: 6px;
            border: none;
            cursor: pointer;
        }
        .btn-add {
            background: #4caf50;
            color: white;
        }
        .btn-toggle {
            background: #2196f3;
            color: white;
        }
        .btn-delete {
            background: #f44336;
            color: white;
        }
        ul {
            list-style: none;
            padding-left: 0;
        }
        li {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.4rem 0;
            border-bottom: 1px solid #eee;
        }
        .item-info {
            flex: 1;
        }
        .item-name.bought {
            text-decoration: line-through;
            color: #888;
        }
        .meta {
            font-size: 0.8rem;
            color: #666;
        }
        .actions {
            display: flex;
            gap: 0.3rem;
            margin-left: 0.5rem;
        }
        @media (max-width: 600px) {
            form {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Family Grocery List 🛒</h1>

        <form method="POST" action="{{ url_for('add') }}">
            <input type="text" name="name" placeholder="Item (eggs, milk...)" required>
            <input type="text" name="quantity" placeholder="Qty (optional)">
            <input type="text" name="added_by" placeholder="Who? (optional)">
            <button class="btn-add" type="submit">Add</button>
        </form>

        {% if items %}
        <ul>
            {% for item in items %}
            <li>
                <div class="item-info">
                    <div class="item-name {% if item[4] == 1 %}bought{% endif %}">
                        {{ item[1] }}
                        {% if item[2] %}
                        ({{ item[2] }})
                        {% endif %}
                    </div>
                    <div class="meta">
                        {% if item[3] %}Added by {{ item[3] }} · {% endif %}
                        {% if item[4] == 1 %}Bought{% else %}Needed{% endif %}
                    </div>
                </div>
                <div class="actions">
                    <form method="POST" action="{{ url_for('toggle', item_id=item[0]) }}">
                        <button class="btn-toggle" type="submit">
                            {% if item[4] == 1 %}Uncheck{% else %}Bought{% endif %}
                        </button>
                    </form>
                    <form method="POST" action="{{ url_for('delete', item_id=item[0]) }}">
                        <button class="btn-delete" type="submit">X</button>
                    </form>
                </div>
            </li>
            {% endfor %}
        </ul>
        {% else %}
        <p>No items yet. Add something above!</p>
        {% endif %}
    </div>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    items = get_items()
    return render_template_string(TEMPLATE, items=items)


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    quantity = request.form.get("quantity", "").strip()
    added_by = request.form.get("added_by", "").strip()
    if name:
        add_item(name, quantity, added_by)
    return redirect(url_for("index"))


@app.route("/toggle/<int:item_id>", methods=["POST"])
def toggle(item_id):
    toggle_item(item_id)
    return redirect(url_for("index"))


@app.route("/delete/<int:item_id>", methods=["POST"])
def delete(item_id):
    delete_item(item_id)
    return redirect(url_for("index"))


import os

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))  # Render sets PORT for you
    app.run(host="0.0.0.0", port=port)