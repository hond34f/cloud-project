from flask import Flask, request, redirect, render_template_string
import psycopg2

app = Flask(__name__)

def db():
    return psycopg2.connect(dbname="noticeboard", user="nb_user",
                            password="nb_pass", host="localhost")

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
