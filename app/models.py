import re
from flaskproject.app import USERS, EXPRS, QUEST
from abc import ABC, abstractmethod


class User:
    def __init__(self, user_id, first_name, last_name, phone, email, score=0):
        self.user_id = user_id
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.email = email
        self.score = score
        self.history = []

    @staticmethod
    def is_valid_id(user_id):
        return user_id < 0 or user_id >= len(USERS)

    @staticmethod
    def is_valid_email(email):
        return re.match(r"[^@]+@[^@]+\.[^@]+", email)

    @staticmethod
    def is_valid_phone(phone):
        return re.match(r"^\+?[1-9][0-9]{7,14}$", phone)

    def increase_score(self, amount=1):
        self.score += amount

    def repr(self):
        return f"({self.user_id}) {self.first_name} {self.last_name}"

    def solve(self, task, user_answer):
        if not isinstance(task, Question) and not isinstance(task, Expression):
            return

        result = task.to_dict()
        result["user_answer"] = user_answer
        result["reward"] = task.reward if user_answer == task.answer else 0
        self.history.append(result)

    def __lt__(self, other):
        return self.score < other.score

    def to_dict(self):
        return dict(
            {
                "id": self.user_id,
                "first_name": self.first_name,
                "last_name": self.last_name,
                "score": self.score,
            }
        )

    @staticmethod
    def get_leaderboard():
        return [user.to_dict() for user in sorted(USERS, reverse=True)]


class Expression:
    def __init__(self, expr_id, operation, *values, reward=None):
        self.id = expr_id
        self.operation = operation
        self.values = values
        self.answer = self.__evaluate()
        if reward is None:
            reward = len(values) - 1
        self.reward = reward
        self.type = "expression"

    @staticmethod
    def is_valid_id(expr_id):
        return expr_id < 0 or expr_id >= len(EXPRS)

    def __evaluate(self):
        return eval(self.to_string())

    def to_string(self):
        expr_str = str(self.values[0]) + "".join(
            f" {self.operation} {value}" for value in self.values[1::]
        )
        return expr_str

    def repr(self):
        return f"({self.id}) {self.to_string()} = {self.answer}"

    def to_dict(self):
        return dict(
            {
                "id": self.id,
                "operation": self.operation,
                "values": self.values,
                "string_expression": self.to_string(),
            }
        )


class Question(ABC):
    def __init__(self, id, title, description, reward=None):
        self.id = id
        self.title = title
        self.description = description
        if reward is None:
            reward = 1
        self.reward = reward

    @property
    @abstractmethod
    def answer(self):
        pass

    def repr(self):
        return f"({self.id}) {self.title}"

    @staticmethod
    def is_valid_id(quest_id):
        return quest_id < 0 or quest_id >= len(QUEST)


class OneAnswer(Question):
    def __init__(self, id, title, description, answer, reward=None):
        Question.__init__(self, id, title, description, reward)
        self.type = "ONE-ANSWER"
        if self.is_valid(answer):
            self._answer = answer
        else:
            self._answer = None

    @property
    def answer(self):
        return self._answer

    @answer.setter
    def answer(self, value: str):
        if self.is_valid(value):
            self._answer = value

    @staticmethod
    def is_valid(answer):
        return isinstance(answer, str)

    def to_dict(self):
        return dict(
            {
                "id": self.id,
                "title": self.title,
                "description": self.description,
                "type": "ONE-ANSWER",
            }
        )


class MultipleChoice(Question):
    def __init__(self, id, title, description, answer: int, choices: list, reward=None):
        Question.__init__(self, id, title, description, reward)
        self.type = "MULTIPLE-CHOICE"
        self.choices = choices
        self._answer = answer
        if self.is_valid(answer, choices):
            self.choices = choices
            self._answer = answer
        else:
            self._answer = None
            self.choices = None

    @property
    def answer(self):
        return self._answer

    @answer.setter
    def answer(self, value: int):
        if self.is_valid(value, self.choices):
            self._answer = value

    @staticmethod
    def is_valid(answer, choices):
        if not isinstance(answer, int) or not isinstance(choices, list):
            return False
        if answer <= 0 or answer > len(choices):
            return False
        return True

    def to_dict(self):
        return dict(
            {
                "id": self.id,
                "title": self.title,
                "description": self.description,
                "type": "MULTIPLE-CHOICE",
                "choices": self.choices,
            }
        )
