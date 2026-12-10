import os, sqlite3, subprocess, ipaddress, json
from flask import Flask, request, session, abort, render_template_string, jsonify
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", os.urandom(32)),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

def db():
    return sqlite3.connect("users.db")

@app.route("/register", methods=["POST"])
def register():
    pwd = generate_password_hash(request.form["password"])
    with db() as c:
        c.execute("INSERT INTO users(name,pwd) VALUES(?,?)",
                  (request.form["name"], pwd))
    return "ok"

@app.route("/login", methods=["POST"])
def login():
    row = db().execute("SELECT id,pwd FROM users WHERE name=?",
                       (request.form["name"],)).fetchone()
    if row and check_password_hash(row[1], request.form["password"]):
        session.clear()
        session["uid"] = row[0]
        return "welcome"
    return "denied", 401

@app.route("/hello")
def hello():
    return render_template_string("<h1>Hello {{ n }}</h1>", n=request.args.get("n", ""))

@app.route("/ping")
def ping():
    try:
        ip = str(ipaddress.ip_address(request.args["host"]))
    except (ValueError, KeyError):
        abort(400)
    out = subprocess.run(["/bin/ping", "-c1", ip], capture_output=True, text=True, timeout=5)  # nosec B603
    return out.stdout

@app.route("/profile/<int:uid>")
def profile(uid):
    if session.get("uid") != uid:
        abort(403)
    row = db().execute("SELECT id,name FROM users WHERE id=?", (uid,)).fetchone()
    return jsonify(row)

@app.route("/restore", methods=["POST"])
def restore():
    return jsonify(json.loads(request.form["data"]))

if __name__ == "__main__":
    app.run()
