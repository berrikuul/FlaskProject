from flaskproject.app import app, QUEST, models, USERS
from flask import request, Response, render_template
import json
from http import HTTPStatus
import random


@app.post("/questions/create")
def create_questions():
    data = request.form
    title = data["title"]
    description = data["description"]
    question_type = data["type"]
    question_id = len(QUEST)
    question = None
    if question_type == "ONE-ANSWER":
        answer = data["answer"]
        if not models.OneAnswer.is_valid(answer):
            return Response(status=HTTPStatus.BAD_REQUEST)
        question = models.OneAnswer(question_id, title, description, answer, reward=1)

    elif question_type == "MULTIPLE-CHOICE":
        choices = f'{data["choices1"]}, {data["choices2"]}, {data["choices3"]}, {data["choices4"]}'
        choices = choices.split(",")
        answer = int(data["answer1"])
        if not models.MultipleChoice.is_valid(answer, choices):
            return Response("Error", status=HTTPStatus.BAD_REQUEST)
        question = models.MultipleChoice(
            question_id, title, description, answer, choices, reward=1
        )

    if question is None:
        return Response(
            "Question must be of ONE-ANSWER or MULTIPLE-CHOICE",
            status=HTTPStatus.BAD_REQUEST,
        )

    QUEST.append(question)

    return render_template("QUEST/new_quest.html", question=question)


@app.get("/questions/random")
def get_random_questions():
    if len(QUEST) == 0:
        return Response("Нет вопросов, создайте вопросы", status=HTTPStatus.NOT_FOUND)
    question_id = random.randint(0, len(QUEST) - 1)
    question = QUEST[question_id]
    return render_template("QUEST/random_quest.html", question=question)


@app.post("/questions/solve")
def solve_questions():
    data = request.form
    question_id = int(data["question_id"])
    user_id = int(data["user_id"])
    user_answer = data["user_answer"]
    if models.User.is_valid_id(user_id):
        return Response("error", status=HTTPStatus.NOT_FOUND)
    question = QUEST[question_id]
    if models.Question.is_valid_id(question_id):
        return Response("error12", status=HTTPStatus.NOT_FOUND)
    user = USERS[user_id]
    if isinstance(question, models.MultipleChoice):
        try:
            user_answer = int(data["user_answer"])
        except ValueError:
            return Response("Введите число", status=HTTPStatus.BAD_REQUEST)
    if isinstance(question, models.OneAnswer):
        if not isinstance(user_answer, str):
            return Response("Введите строчку", status=HTTPStatus.BAD_REQUEST)

    if user_answer == question.answer:
        user.increase_score(question.reward)
        result = "Correct"
        reward = question.reward
    else:
        result = "Wrong"
        reward = 0

    user.solve(question, user_answer)

    return render_template(
        "QUEST/answer_quest.html", question=question, result=result, reward=reward
    )
