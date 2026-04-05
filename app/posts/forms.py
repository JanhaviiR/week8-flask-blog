from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.models import Category


class PostForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    summary = TextAreaField("Summary", validators=[DataRequired(), Length(max=320)])
    content = TextAreaField("Content", validators=[DataRequired(), Length(min=50)])
    category = SelectField("Category", coerce=int, validators=[DataRequired()])
    tags = StringField("Tags", validators=[Optional(), Length(max=200)])
    image = FileField("Featured Image", validators=[FileAllowed(["jpg", "jpeg", "png", "gif", "webp"])])
    book = FileField("Book or Document", validators=[FileAllowed(["pdf", "doc", "docx", "epub", "txt"])])
    submit = SubmitField("Publish")

    def set_category_choices(self):
        self.category.choices = [
            (category.id, category.name)
            for category in Category.query.order_by(Category.name).all()
        ]
