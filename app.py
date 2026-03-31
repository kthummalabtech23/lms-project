from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret"

# DATABASE
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT, author TEXT, status TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS reserved (username TEXT, book TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS requests (username TEXT, book TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS fines (username TEXT, amount INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS feedback (username TEXT, message TEXT)")

    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template("role.html")

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES (?,?)",(u,p))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("signup.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
        data = c.fetchone()
        conn.close()

        if data:
            session['user'] = u
            return redirect('/user')
        else:
            return "Invalid Login"

    return render_template("login.html")

@app.route('/user')
def user():
    return render_template("user.html")

@app.route('/search', methods=['POST'])
def search():
    name = request.form['book']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE title LIKE ?",('%'+name+'%',))
    data = c.fetchall()
    conn.close()

    if data:
        return render_template("result.html", data=data)
    return "Not Available"

@app.route('/reserve/<book>')
def reserve(book):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO reserved VALUES (?,?)",(session['user'],book))
    conn.commit()
    conn.close()
    return "Book Reserved"

@app.route('/request', methods=['POST'])
def request_book():
    book = request.form['book']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO requests VALUES (?,?)",(session['user'],book))
    conn.commit()
    conn.close()

    return "Request Sent"

@app.route('/fine')
def fine():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT amount FROM fines WHERE username=?",(session['user'],))
    data = c.fetchall()
    conn.close()

    return render_template("fine.html", data=data)

@app.route('/feedback', methods=['GET','POST'])
def feedback():
    if request.method == 'POST':
        msg = request.form['msg']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO feedback VALUES (?,?)",(session['user'],msg))
        conn.commit()
        conn.close()

        return "Feedback Submitted"

    return render_template("feedback.html")

@app.route('/librarian')
def librarian():
    return render_template("librarian.html")

@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    author = request.form['author']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO books (title,author,status) VALUES (?,?,?)",(title,author,"Available"))
    conn.commit()
    conn.close()

    return "Book Added"

@app.route('/update', methods=['POST'])
def update():
    book = request.form['book']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("UPDATE books SET status='Available' WHERE title=?", (book,))
    conn.commit()
    conn.close()

    return "Updated"

@app.route('/requests')
def requests():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM requests")
    data = c.fetchall()
    conn.close()

    return render_template("requests.html", data=data)

@app.route('/addfine', methods=['POST'])
def addfine():
    user = request.form['user']
    amount = request.form['amount']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO fines VALUES (?,?)",(user,amount))
    conn.commit()
    conn.close()

    return "Fine Added"

if __name__ == '__main__':
    app.run(debug=True)