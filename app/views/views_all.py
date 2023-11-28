from flaskproject.app import app, USERS, EXPRS, QUEST
from flask import render_template
from flaskproject.app.views.expresstions import get_expr_id as expr


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/math")
def expr():
    return render_template("EXPRS/expressions.html")


@app.route("/questions")
def quest():
    return render_template("QUEST/questions.html")


@app.route("/users")
def users():
    return render_template("USERS/users.html")
