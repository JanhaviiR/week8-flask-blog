import pytest

from app import create_app, db
from app.models import Category, User, unique_slug
from config import TestConfig


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        category = Category(name="Testing", slug=unique_slug(Category, "Testing"))
        user = User(username="tester", email="tester@example.com", bio="Test bio", is_admin=True)
        user.set_password("password123")
        db.session.add_all([category, user])
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
