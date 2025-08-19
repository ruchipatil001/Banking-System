from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Secret key for session

# MySQL configuration (replace with your own details)
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'  # Your MySQL username
MYSQL_PASSWORD = 'root@123'  # Your MySQL password
MYSQL_DATABASE = 'banking_system'

# Function to get a database connection
def get_db_connection():
    conn = mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE
    )
    return conn

# Route to home page
@app.route('/')
def index():
    if 'username' in session:
        return render_template('index.html', username=session['username'])
    return redirect(url_for('login'))

# Route to login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):  # user[2] is the hashed password
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return "Invalid credentials. Please try again."

    return render_template('login.html')

# Route to registration page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            return f"Error: {err}"

    return render_template('register.html')

# Route to deposit money
@app.route('/deposit', methods=['POST'])
def deposit():
    if 'username' in session:
        amount = float(request.form['amount'])

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM users WHERE username=%s", (session['username'],))
        balance = cursor.fetchone()[0]

        new_balance = balance + amount
        cursor.execute("UPDATE users SET balance=%s WHERE username=%s", (new_balance, session['username']))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))
    return redirect(url_for('login'))

# Route to withdraw money
@app.route('/withdraw', methods=['POST'])
def withdraw():
    if 'username' in session:
        amount = float(request.form['amount'])

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM users WHERE username=%s", (session['username'],))
        balance = cursor.fetchone()[0]

        if balance >= amount:
            new_balance = balance - amount
            cursor.execute("UPDATE users SET balance=%s WHERE username=%s", (new_balance, session['username']))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
        else:
            conn.close()
            return "Insufficient funds."
    return redirect(url_for('login'))

# Route to logout
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)
