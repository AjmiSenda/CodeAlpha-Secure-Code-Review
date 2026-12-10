import sqlite3, hashlib, subprocess, pickle, base64
from flask import Flask, request, render_template_string, session

app = Flask(__name__)
app.secret_key = "supersecret123"                      # (1)

def db():
    return sqlite3.connect("users.db")

@app.route("/register", methods=["POST"])
def register():
    pwd = hashlib.md5(request.form["password"].encode()).hexdigest()   # (2)
    db().execute(f"INSERT INTO users(name,pwd) VALUES('{request.form['name']}','{pwd}')")  # (3)
    return "ok"

@app.route("/login", methods=["POST"])
def login():
    q = f"SELECT id FROM users WHERE name='{request.form['name']}' AND pwd='{hashlib.md5(request.form['password'].encode()).hexdigest()}'"
    row = db().execute(q).fetchone()                   # (3)
    if row:
        session["uid"] = row[0]
        return "welcome"
    return "denied", 401

@app.route("/hello")
def hello():
    return render_template_string("<h1>Hello " + request.args.get("n", "") + "</h1>")  # (4)

@app.route("/ping")
def ping():
    return subprocess.check_output("ping -c1 " + request.args["host"], shell=True)    # (5)

@app.route("/profile/<int:uid>")
def profile(uid):
    return str(db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone())      # (6)

@app.route("/restore", methods=["POST"])
def restore():
    return str(pickle.loads(base64.b64decode(request.form["data"])))                   # (7)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")                                                # (8)
