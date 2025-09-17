from flask import Flask, render_template, request, redirect, session, g
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"
DATABASE = 'users.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# Create user table if not exists
def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL)''')
        db.commit()

@app.route('/')
def index():
    if 'user' in session:
        return redirect('/home')
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        db = get_db()
        cur = db.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        result = cur.fetchone()
        if result:
            session['user'] = user
            return redirect('/home')
        else:
            error = "❌ Invalid username or password."
    return render_template('login.html', error=error)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        try:
            db = get_db()
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user, pwd))
            db.commit()
            return redirect('/login')
        except sqlite3.IntegrityError:
            error = "⚠️ Username already exists. Try another one."
    return render_template('signup.html', error=error)


@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/login')
    return render_template('home.html', username=session['user'])

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
