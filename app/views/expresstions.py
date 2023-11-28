from flaskproject.app import app, USERS, EXPRS, models
from flask import request, Response, render_template
import json
from http import HTTPStatus
import random


@app.post("/math/expression")
def generate_expr():
    data = request.form
    expr_id = str(len(EXPRS))
    count_nums = int(data["count_nums"])
    operation = data["operation"]
    if operation == "random":
        operation = random.choice(["+", "*", "-", "//", "**"])
    min_num = int(data["min"])
    max_num = int(data["max"])

    if count_nums <= 1 or (count_nums > 2 and operation not in {"+", "*"}):
        return Response(status=HTTPStatus.BAD_REQUEST)

    values = [random.randint(min_num, max_num) for _ in range(count_nums)]

    expression = models.Expression(expr_id, operation, *values)
    EXPRS.append(expression)

    return render_template("EXPRS/new_expr.html", expr=expression)


@app.post("/math/expr")
def get_expr_id():
    data = request.form
    expr_id = int(data["expr_id"])
    if models.Expression.is_valid_id(expr_id):
        return Response(status=HTTPStatus.NOT_FOUND)

    expression = EXPRS[expr_id]

    return render_template("EXPRS/search_expr.html", expr=expression)


@app.post("/math/solve")
def solve_expr():
    data = request.form
    user_id = int(data["user_id"])
    user_answer = int(data["user_answer"])
    expr_id = int(data["expr_id"])
    expression = EXPRS[expr_id]

    if models.User.is_valid_id(user_id):
        return Response(status=HTTPStatus.NOT_FOUND)
    if models.Expression.is_valid_id(expr_id):
        return Response(status=HTTPStatus.NOT_FOUND)

    user = USERS[user_id]

    if user_answer == expression.answer:
        user.increase_score(expression.reward)
        result = "correct"
        reward = expression.reward
    else:
        result = "wrong"
        reward = 0
    user.solve(expression, user_answer)

    return render_template("EXPRS/solve_expr.html", expr=expression, result=result, reward=reward)
