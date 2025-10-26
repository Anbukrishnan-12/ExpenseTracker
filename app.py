from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # You can change this to anything random

# --- Database Setup ---
conn = sqlite3.connect('expenses.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    amount REAL,
    date TEXT
)''')
conn.commit()
conn.close()

# --- LOGIN CONFIG ---
USERNAME = "admin"
PASSWORD = "1234"

# --- LOGIN PAGE ---
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        if user == USERNAME and pwd == PASSWORD:
            session['user'] = user
            return redirect('/home')
        else:
            return render_template('login.html', error="Invalid Username or Password")
    return render_template('login.html')


# --- MAIN PAGE ---
@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/')
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT * FROM expenses ORDER BY date DESC")
    data = c.fetchall()
    conn.close()
    return render_template('index.html', expenses=data)


@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user' not in session:
        return redirect('/')
    if request.method == 'POST':
        category = request.form['category']
        amount = float(request.form['amount'])
        date = request.form['date'] or datetime.date.today().isoformat()

        conn = sqlite3.connect('expenses.db')
        c = conn.cursor()
        c.execute("INSERT INTO expenses (category, amount, date) VALUES (?, ?, ?)", (category, amount, date))
        conn.commit()
        conn.close()

        return redirect('/home')
    return render_template('add.html')


@app.route('/insights')
def insights():
    if 'user' not in session:
        return redirect('/')
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    data = c.fetchall()
    conn.close()
    return render_template('insights.html', data=data)


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
