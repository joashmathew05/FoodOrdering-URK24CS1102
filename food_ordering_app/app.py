import os
import sqlite3

from flask import Flask, g, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "dev-secret-key"

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "food_ordering.db")
STATUSES = ["Preparing", "Out for delivery", "Delivered"]


# ---------- Database ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            total REAL NOT NULL,
            payment TEXT NOT NULL,
            delivery TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL
        );
        """
    )
    if db.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO menu (name, price) VALUES (?, ?)",
            [
                ("Margherita Pizza", 249),
                ("Veg Burger", 129),
                ("Chicken Biryani", 199),
                ("Paneer Wrap", 109),
                ("Cold Coffee", 79),
            ],
        )
    db.commit()
    db.close()


# ---------- Cart (kept in the session) ----------
def cart_details():
    items, total = [], 0
    for item_id, qty in session.get("cart", {}).items():
        row = get_db().execute("SELECT * FROM menu WHERE id = ?", (item_id,)).fetchone()
        if row:
            subtotal = row["price"] * qty
            items.append({"name": row["name"], "quantity": qty, "subtotal": subtotal})
            total += subtotal
    return items, total


# ---------- Routes: menu, cart, payment and delivery in one app ----------
@app.route("/")
def index():
    db = get_db()
    menu = db.execute("SELECT * FROM menu").fetchall()
    cart_items, cart_total = cart_details()
    orders = db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    order_items = {
        o["id"]: db.execute(
            "SELECT name, quantity FROM order_items WHERE order_id = ?", (o["id"],)
        ).fetchall()
        for o in orders
    }
    return render_template(
        "index.html",
        menu=menu,
        cart_items=cart_items,
        cart_total=cart_total,
        orders=orders,
        order_items=order_items,
    )


@app.route("/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    cart = session.get("cart", {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    session["cart"] = cart
    return redirect(url_for("index") + "#cart")


@app.route("/checkout", methods=["POST"])
def checkout():
    items, total = cart_details()
    customer = request.form.get("customer", "").strip()
    if not items or not customer:
        return redirect(url_for("index") + "#cart")
    db = get_db()
    cur = db.execute(
        "INSERT INTO orders (customer, total, payment, delivery) VALUES (?, ?, ?, ?)",
        (customer, total, "Paid", STATUSES[0]),
    )
    db.executemany(
        "INSERT INTO order_items (order_id, name, quantity, price) VALUES (?, ?, ?, ?)",
        [(cur.lastrowid, i["name"], i["quantity"], i["subtotal"] / i["quantity"]) for i in items],
    )
    db.commit()
    session.pop("cart", None)
    return redirect(url_for("index") + "#orders")


@app.route("/advance/<int:order_id>", methods=["POST"])
def advance(order_id):
    db = get_db()
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order and order["delivery"] != STATUSES[-1]:
        next_status = STATUSES[STATUSES.index(order["delivery"]) + 1]
        db.execute("UPDATE orders SET delivery = ? WHERE id = ?", (next_status, order_id))
        db.commit()
    return redirect(url_for("index") + "#orders")


init_db()

if __name__ == "__main__":
    app.run(debug=True)
