from flask import Flask


app = Flask(__name__)

USERS = []
EXPRS = []
QUEST = []

from flaskproject.app.views import views_all
from flaskproject.app import views
from flaskproject.app import models
