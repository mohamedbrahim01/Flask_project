from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # ضروري للجلسات

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            msg = "Invalid username or password"
    return render_template('login.html', msg=msg)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    msg = ""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form.get('email', '')
        try:
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, password, email))
            conn.commit()
            conn.close()
            session['username'] = username
            return redirect(url_for('dashboard'))
        except:
            msg = "Username already exists!"
    return render_template('signup.html', msg=msg)

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']

    # جلب بيانات المستخدم بشكل آمن
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT id, username, password, email FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()

    if not user:
        return redirect(url_for('login'))

    # إذا ما فيش email حط قيمة فارغة
    email = user[3] if len(user) > 3 and user[3] else ""
    msg = ""

    if request.method == 'POST':
        new_username = request.form['username']
        new_password = request.form['password']
        new_email = request.form['email']

        try:
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute("""
                UPDATE users
                SET username=?, password=?, email=?
                WHERE username=?
            """, (new_username, new_password, new_email, username))
            conn.commit()
            conn.close()

            session['username'] = new_username  # تحديث الجلسة بعد تعديل الاسم
            msg = "Profile updated successfully!"
            username = new_username
            email = new_email
        except:
            msg = "Error: Username might already exist!"

    return render_template('dashboard.html', username=username, email=email, msg=msg)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if 'username' not in session:
        return redirect(url_for('login'))

    msg = ""
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        # هنا ممكن تحفظ الرسائل في قاعدة بيانات أو تبعتها لإيميل (اختياري)
        msg = "Thank you! Your message has been received."

    return render_template('contact.html', msg=msg)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
