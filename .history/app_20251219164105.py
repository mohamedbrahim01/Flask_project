from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "super_secret_key"   # ضروري للـ session

# ======================
# Database Initialization
# ======================
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Messages table (Contact Us)
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ======================
# Routes
# ======================

# Home Page (Landing Page)
@app.route('/')
def home():
    return render_template('home.html')


# Signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    msg = ""

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        try:
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
            conn.close()

            return redirect(url_for('login'))

        except:
            msg = "Username already exists!"

    return render_template('signup.html', msg=msg)


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ""

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect(url_for('contact'))
        else:
            msg = "Invalid username or password"

    return render_template('login.html', msg=msg)


# Contact Us (Protected Page)
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if 'user' not in session:
        return redirect(url_for('login'))

    success = False

    if request.method == 'POST':
        email = request.form['email']
        message = request.form['message']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute(
            "INSERT INTO messages (username, email, message) VALUES (?, ?, ?)",
            (session['user'], email, message)
        )
        conn.commit()
        conn.close()

        success = True

    return render_template(
        'contact.html',
        success=success,
        user=session['user']
    )


# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


# ======================
# Run App
# ======================
if __name__ == '__main__':
    app.run(debug=True)
