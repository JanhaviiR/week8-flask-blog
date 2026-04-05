from app import db
from app.models import Category, Post, User, unique_slug


def login(client):
    return client.post(
        "/auth/login",
        data={"email": "tester@example.com", "password": "password123"},
        follow_redirects=True,
    )


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Personal Blog" in response.data


def test_user_can_login(client):
    response = login(client)
    assert b"Welcome back" in response.data


def test_create_post_flow(app, client):
    login(client)
    with app.app_context():
        category = Category.query.first()

    response = client.post(
        "/posts/create",
        data={
            "title": "My First Test Post",
            "summary": "A concise summary for the test post.",
            "content": "This is a longer body for the test post that clears the minimum content length requirement.",
            "category": category.id,
            "tags": "flask, testing",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"My First Test Post" in response.data

    with app.app_context():
        assert Post.query.filter_by(title="My First Test Post").first() is not None
