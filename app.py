import os
from flask import Flask, request, redirect, render_template_string
import psycopg2

app = Flask(__name__)

def db():
    return psycopg2.connect(
        dbname=os.environ.get("DB_NAME", "noticeboard"),
        user=os.environ.get("DB_USER", "nb_user"),
        password=os.environ.get("DB_PASSWORD", "nb_pass"),
        host=os.environ.get("DB_HOST", "localhost"))

PAGE = """
<h1>Course Notice Board</h1>
<form method="post" action="/add">
  <input name="title" placeholder="Title" required>
  <input name="content" placeholder="Content" required>
  <button>Add</button>
</form>
{% for t, c, d in rows %}
  <p><b>{{t}}</b> - {{c}} <small>({{d}})</small></p>
{% endfor %}
"""

@app.route("/")
def index():
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT title, content, created_at FROM notices ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, rows=rows)

@app.route("/add", methods=["POST"])
def add():
    conn = db()
    cur = conn.cursor()
    cur.execute("INSERT INTO notices (title, content) VALUES (%s, %s)",
                (request.form["title"], request.form["content"]))
    conn.commit()
    conn.close()
    return redirect("/")
