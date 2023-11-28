import os.path

from flaskproject.app import app, USERS, models
from flask import request, Response, url_for, render_template
import json
from http import HTTPStatus
import matplotlib as mt
import matplotlib.pyplot as plt


@app.post("/user/create")
def user_create():
    data = request.form
    user_id = str(len(USERS))
    first_name = data["first_name"]
    last_name = data["last_name"]
    phone = data["phone"]
    email = data["email"]
    password = data["password"]

    if not models.User.is_valid_phone(phone):
        return Response(
            "Вы ввели несуществующий номер телефона", status=HTTPStatus.BAD_REQUEST
        )

    if not models.User.is_valid_email(email):
        return Response(
            "Вы ввели несуществующую эл.почту", status=HTTPStatus.BAD_REQUEST
        )
    user = models.User(user_id, first_name, last_name, phone, email)

    USERS.append(user)

    return render_template("USERS/new_user.html", user=user)


@app.post("/user/search")
def get_user():
    data = request.form
    user_id = int(data["user_id"])
    if models.User.is_valid_id(user_id):
        return Response(
            "Вы ввели неверный id пользователя", status=HTTPStatus.NOT_FOUND
        )
    user = USERS[user_id]

    return render_template("USERS/search_user.html", user=user)


@app.post("/users/id/history")
def get_user_history():
    data = request.form
    user_id = int(data["user_id"])
    if models.User.is_valid_id(user_id):
        return Response(
            "Вы ввели неверный id пользователя", status=HTTPStatus.NOT_FOUND
        )
    user = USERS[user_id]
    history = user.history

    return render_template("USERS/history_user.html", history=history)


@app.route("/users/leaderboard", methods=["GET", "POST"])
def get_users_leaderboard():
    leaderboard = models.User.get_leaderboard()
    data = request.form
    leaderboard_type = data["type"]

    if leaderboard_type == "graph":
        mt.use("agg")
        fig, ax = plt.subplots()

        user_names = [
            f"{user['first_name']} {user['last_name']} {user['id']}"
            for user in leaderboard
        ]
        user_scores = [user["score"] for user in leaderboard]

        ax.bar(user_names, user_scores)

        ax.set_ylabel("User score")
        ax.set_title("User leaderboard by score")

        plt.savefig("app/static/images/users_leaderboard.jpg")

        return render_template("rating.html")

    elif leaderboard_type == "table":
        leaderboard = [user.to_dict() for user in sorted(USERS, reverse=True)]
        return render_template("rating_leaderboard.html", leaderboard=leaderboard)

    else:
        return Response("Error", status=HTTPStatus.BAD_REQUEST)
