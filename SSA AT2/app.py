from flask import Flask, render_template, request, redirect, session, url_for
import db
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "potatocorner_simple_secret"

db.InitDB()

# Home page
@app.route("/")
def Home():
    menu = db.GetAllMenu()
    store_info = {
        "name": "Potato Corner",
        "address": "Shop 8Q/351 Oran Park Dr, Oran Park NSW 2570",
        "note": "Order online and pick up in-store. Pay when you collect"
    }
    return render_template("index.html", menu=menu, store=store_info)

# Item details + reviews
@app.route("/item/<int:item_id>")
def ItemDetails(item_id):
    item = db.GetMenuById(item_id)
    if item is None:
        return "Item not found", 404
    reviews = db.GetReviewsByMenu(item_id)
    return render_template("item_details.html", item=item, reviews=reviews)

# Login
@app.route("/login", methods=["GET", "POST"])
def Login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.CheckLogin(username, password)

        if user:

            if user["points"] == 0:
                db.UpdatePoints(user["id"], 50)
                user["points"] = 50
                session["just_earned_points"] = True

            session["id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("Home"))

        return render_template("login.html", error="Invalid username or password.")

    return render_template("login.html")

@app.route("/logout")
def Logout():
    session.clear()
    return redirect(url_for("Home"))

# Register
@app.route("/register", methods=["GET", "POST"])
def Register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("register.html", error="Please enter a username and password.")

        if db.RegisterUser(username, password):
            return redirect(url_for("Login"))
        else:
            return render_template("register.html", error="Username already exists or invalid.")

    return render_template("register.html")

# Post review
@app.route("/post_review/<int:menu_id>", methods=["GET", "POST"])
def PostReview(menu_id):
    if session.get("id") is None:
        return redirect(url_for("Login"))

    item = db.GetMenuById(menu_id)
    if item is None:
        return "Item not found", 404

    if request.method == "POST":
        user_id = session["id"]
        title = request.form.get("title", "").strip() or "Untitled review"
        rating = request.form.get("rating", "").strip()
        review_text = request.form.get("review_text", "").strip()
        review_date = datetime.now().strftime("%Y-%m-%d")

        # Validate rating
        try:
            rating_int = int(rating)
            if rating_int < 1 or rating_int > 5:
                raise ValueError()
        except ValueError:
            return render_template("post_review.html", item=item, error="Rating must be 1-5",
                                   title=title, rating=rating, review_text=review_text)

        if not review_text:
            return render_template("post_review.html", item=item, error="Please write a review.",
                                   title=title, rating=rating, review_text=review_text)

        db.AddReview(user_id, menu_id, title, review_date, rating_int, review_text)
        return redirect(url_for("ItemDetails", item_id=menu_id))

    return render_template("post_review.html", item=item)

# Place order
@app.route("/order/<int:menu_id>", methods=["GET", "POST"])
def PlaceOrder(menu_id):
    if "id" not in session:
        return redirect(url_for("Login"))

    item = db.GetMenuById(menu_id)
    if item is None:
        return "Item not found", 404

    if request.method == "POST":
        quantity = request.form.get("quantity", "1").strip()
        use_points = request.form.get("use_points") == "on"

        try:
            qty_int = int(quantity)
            if qty_int <= 0:
                raise ValueError()
        except ValueError:
            return render_template("place_order.html", item=item, error="Invalid quantity")

        user_id = session["id"]

        # Get user points
        conn = db.GetDB()
        user_row = conn.execute("SELECT points FROM users WHERE id = ?", (user_id,)).fetchone()
        user_points = user_row["points"] if user_row else 0

        # Redeem points
        if use_points and user_points >= 50:
            conn.execute("UPDATE users SET points = points - 50 WHERE id = ?", (user_id,))
            conn.commit()

        conn.close()

        db.AddOrder(user_id, menu_id, quantity=qty_int, status="ready for pickup")
        return redirect(url_for("Account"))

    return render_template("place_order.html", item=item)

# Account page
@app.route("/account")
def Account():
    if "id" not in session:
        return redirect(url_for("Login"))

    user_id = session["id"]
    conn = db.GetDB()
    user = conn.execute("SELECT id, username, points FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()

    orders = db.GetOrdersByUser(user_id)
    return render_template("account.html", user=user, orders=orders)

# Reviews page
@app.route("/reviews", methods=["GET", "POST"])
def ReviewsPage():
    menu = db.GetAllMenu()

    conn = db.GetDB()
    rows = conn.execute('''
        SELECT r.id, r.title, r.rating, r.review_text, r.review_date,
               u.username, m.name AS item_name, r.menu_id
        FROM reviews r
        JOIN users u ON r.user_id = u.id
        LEFT JOIN menu m ON r.menu_id = m.id
        ORDER BY r.review_date DESC
    ''').fetchall()
    conn.close()

    if request.method == "POST":
        if "id" not in session:
            return redirect(url_for("Login"))

        menu_id = request.form.get("menu_id")
        title = request.form.get("title", "").strip() or "Untitled review"
        rating = request.form.get("rating", "").strip()
        review_text = request.form.get("review_text", "").strip()
        review_date = datetime.now().strftime("%Y-%m-%d")

        try:
            rating_int = int(rating)
            if rating_int < 1 or rating_int > 5:
                raise ValueError()
        except ValueError:
            return render_template("reviews.html", reviews=rows, menu=menu,
                                   error="Rating must be 1-5",
                                   form_title=title, form_rating=rating, form_text=review_text)

        db.AddReview(session["id"], menu_id, title, review_date, rating_int, review_text)
        return redirect(url_for("ReviewsPage"))

    return render_template("reviews.html", reviews=rows, menu=menu)

if __name__ == "__main__":
    app.run(debug=True, port=5000)