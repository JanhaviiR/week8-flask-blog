from flask_wtf import FlaskForm
from wtforms import HiddenField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class CommentForm(FlaskForm):
    body = TextAreaField("Comment", validators=[DataRequired(), Length(min=5, max=500)])
    parent_id = HiddenField("Parent", validators=[Optional()])
    submit = SubmitField("Add Comment")
