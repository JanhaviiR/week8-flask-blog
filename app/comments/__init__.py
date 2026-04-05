from flask import Blueprint


comments = Blueprint("comments", __name__, url_prefix="/comments")
