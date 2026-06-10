import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE = "potatocorner.db"


def GetDB():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def InitDB():
    db = GetDB()

    db.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            points INTEGER DEFAULT 50
        )''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT,
            price REAL,
            image_filename TEXT
        )''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            menu_id INTEGER,
            quantity INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(menu_id) REFERENCES menu(id)
        )''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            menu_id INTEGER,
            title TEXT,
            review_date TEXT,
            rating INTEGER,
            review_text TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(menu_id) REFERENCES menu(id)
        )''')

    db.commit()

    # Seed menu items if empty — uses the 4 menu photo images
    existing = db.execute("SELECT COUNT(*) FROM menu").fetchone()[0]
    if existing == 0:
        seed_items = [
            # menu-1.png = Flavoured French Fries menu
            ("Original Fries (Reg)", "Classic crispy fries with your choice of flavour — Chilli BBQ, BBQ, Salt, Chicken Salt, Sour Cream & Onion, Ranch O'Cheddar, Cheddar, or Cinnamon & Sugar.", 4.95, "menu-1.png"),
            ("Curly Fries (Reg)", "Fun curly cut fries with your choice of flavour. Available in Reg, Med & Large.", 6.95, "menu-1.png"),
            ("Waffle Fries (Reg)", "Crispy waffle cut fries with your choice of flavour. Available in Reg, Med & Large.", 6.95, "menu-1.png"),
            ("Cheesy Fries (Reg)", "Cheese-coated fries with your choice of flavour. Available in Reg, Med & Large.", 6.95, "menu-1.png"),
            ("Gems Fries (Reg)", "Potato gems with your choice of flavour. Available in Reg, Med & Large.", 6.95, "menu-1.png"),
            ("Sweet Potato Fries (Reg)", "Sweet potato fries with your choice of flavour. Available in Reg, Med & Large.", 6.95, "menu-1.png"),
            # menu-2.png = Loaded Fries & Extras
            ("Cheesy Bacon Loaded Fries", "Loaded french fries topped with cheese sauce and crispy bacon. Available Reg $8.95 / Med $10.95 / Lrg $12.95.", 8.95, "menu-2.png"),
            ("Chipotle Chorizo Loaded Fries", "Loaded fries with chipotle sauce and chorizo. Available Reg $8.95 / Med $10.95 / Lrg $12.95.", 8.95, "menu-2.png"),
            ("Truffle Chicken Loaded Fries", "Loaded fries with truffle mayo and crispy chicken. Available Reg $8.95 / Med $10.95 / Lrg $12.95.", 8.95, "menu-2.png"),
            ("Sour Cream & Sweet Chilli Loaded Fries", "Loaded fries with sour cream and sweet chilli sauce. Available Reg $8.95 / Med $10.95 / Lrg $12.95.", 8.95, "menu-2.png"),
            ("Mozzarella Sticks (3 pcs)", "Golden fried mozzarella sticks, gooey on the inside. 3 pcs $5.45 / 6 pcs $9.45.", 5.45, "menu-2.png"),
            ("Soft Serve Ice Cream", "Creamy soft serve ice cream — ube or vanilla. Cone $2.50 / Cup $4.00.", 2.50, "menu-2.png"),
            ("Donut Fries", "Crispy sweet donut fries — a unique Potato Corner treat.", 9.45, "menu-2.png"),
            ("Soft Drink Can (375ml)", "Ice cold soft drink can. Also available 600ml bottle $5.00.", 3.00, "menu-2.png"),
            # menu-3.png = Burgers & Rice Meals
            ("Classic Cheeseburger", "Mayo, tomato sauce, lettuce, onion, cheese slice plus extra cheese sauce. Solo $13.95 / Combo $18.95.", 13.95, "menu-3.png"),
            ("Deluxe Burger", "Bacon, chipotle mayo, lettuce, onion & cheese slice. Solo $13.95 / Combo $18.95.", 13.95, "menu-3.png"),
            ("Truffle Delight Burger", "Truffle mayo, lettuce, onion & cheese slice. Solo $13.95 / Combo $18.95.", 13.95, "menu-3.png"),
            ("Ultimate Burger", "Mayo, tomato sauce, lettuce, onion, cheese slice plus original fries sandwiched in between. Solo $13.95 / Combo $18.95.", 13.95, "menu-3.png"),
            ("Burger Steak Rice Meal", "Burger steak with rice. 1 piece $17.95 / 2 pieces $21.95.", 17.95, "menu-3.png"),
            ("Fried Chicken Rice Meal", "Fried chicken with rice. 2 pieces $17.95 / 3 pieces $20.95.", 17.95, "menu-3.png"),
            ("Chicken Spring Roll (3 pcs)", "3 chicken spring rolls with rice and dip $13.95. Spring roll per piece $2.95.", 13.95, "menu-3.png"),
            # menu-4.png = Fried Chicken
            ("Fried Chicken 2pc Combo", "2 pieces of fried chicken combo with flavoured fries and a drink.", 17.95, "menu-4.png"),
            ("Fried Chicken 3pc Combo", "3 pieces of fried chicken combo with flavoured fries and a drink.", 19.95, "menu-4.png"),
            ("5 Wings Combo", "5 wings with flavoured fries and a drink.", 16.95, "menu-4.png"),
            ("Kids 2 Wings Combo", "2 wings with fries and a juice — perfect for kids.", 10.45, "menu-4.png"),
            ("Kids 6 Nuggets Combo", "6 nuggets with fries and a juice.", 10.45, "menu-4.png"),
            ("Chicken Nuggets (6 pcs)", "6 pieces of crispy chicken nuggets. 12 pcs $10.95 / 20 pcs $15.95.", 6.95, "menu-4.png"),
            ("8 Nuggets Combo", "8 nuggets with flavoured fries and a drink.", 13.95, "menu-4.png"),
            ("Chicken Box 1pc", "1 piece thigh or breast. 5 pieces mixed $17.95 / 10 pieces mixed $29.95.", 5.95, "menu-4.png"),
            ("6 Wings + 1 Dip", "6 wings with your choice of dip. 12 wings + 2 dips $18.95.", 10.95, "menu-4.png"),
        ]
        for item in seed_items:
            try:
                db.execute("INSERT INTO menu (name, description, price, image_filename) VALUES (?, ?, ?, ?)", item)
            except sqlite3.IntegrityError:
                pass
        db.commit()

    db.close()


def GetAllMenu():
    db = GetDB()
    rows = db.execute("SELECT * FROM menu ORDER BY name").fetchall()
    db.close()
    return rows


def GetMenuById(menu_id):
    db = GetDB()
    row = db.execute("SELECT * FROM menu WHERE id = ?", (menu_id,)).fetchone()
    db.close()
    return row


def GetReviewsByMenu(menu_id):
    db = GetDB()
    rows = db.execute('''
        SELECT r.id, r.user_id, r.menu_id, r.title, r.rating, r.review_text, r.review_date, u.username
        FROM reviews r JOIN users u ON r.user_id = u.id
        WHERE r.menu_id = ?
        ORDER BY r.review_date DESC
    ''', (menu_id,)).fetchall()
    db.close()
    return rows


def GetReviewById(review_id):
    db = GetDB()
    row = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
    db.close()
    return row


def CheckLogin(username, password):
    db = GetDB()
    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    db.close()
    if user is not None and check_password_hash(user['password'], password):
        return user
    return None


def RegisterUser(username, password):
    if not username or not password:
        return False
    db = GetDB()
    hash_pw = generate_password_hash(password)
    try:
        db.execute("INSERT INTO users(username, password, points) VALUES(?,?,?)", (username, hash_pw, 50))
        db.commit()
        db.close()
        return True
    except sqlite3.IntegrityError:
        db.close()
        return False


def AddReview(user_id, menu_id, title, review_date, rating, review_text):
    if not (menu_id and title and review_date and rating and review_text):
        return False
    db = GetDB()
    db.execute('''
        INSERT INTO reviews(user_id, menu_id, title, review_date, rating, review_text)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, menu_id, title, review_date, rating, review_text))
    db.commit()
    db.close()
    return True


def AddMenuItem(name, description, price, image_filename=None):
    db = GetDB()
    try:
        db.execute("INSERT INTO menu (name, description, price, image_filename) VALUES (?, ?, ?, ?)",
                   (name, description, price, image_filename))
        db.commit()
        db.close()
        return True
    except sqlite3.IntegrityError:
        db.close()
        return False


def AddOrder(user_id, menu_id, quantity=1, status='pending'):
    db = GetDB()
    db.execute("INSERT INTO orders (user_id, menu_id, quantity, status) VALUES (?, ?, ?, ?)",
               (user_id, menu_id, quantity, status))
    db.execute("UPDATE users SET points = points + ? WHERE id = ?", (5 * quantity, user_id))
    db.commit()
    db.close()
    return True


def GetOrdersByUser(user_id):
    db = GetDB()
    rows = db.execute('''
        SELECT o.id, o.menu_id, o.quantity, o.status, o.created_at, m.name AS menu_name
        FROM orders o LEFT JOIN menu m ON o.menu_id = m.id
        WHERE o.user_id = ?
        ORDER BY o.created_at DESC
    ''', (user_id,)).fetchall()
    db.close()
    return rows


def UpdateReview(review_id, new_text, new_rating, new_title=None):
    db = GetDB()
    if new_title is not None:
        db.execute("""
            UPDATE reviews SET review_text = ?, rating = ?, title = ? WHERE id = ?
        """, (new_text, new_rating, new_title, review_id))
    else:
        db.execute("""
            UPDATE reviews SET review_text = ?, rating = ? WHERE id = ?
        """, (new_text, new_rating, review_id))
    db.commit()
    db.close()


def DeleteReview(review_id):
    db = GetDB()
    db.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    db.commit()
    db.close()