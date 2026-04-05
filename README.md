# Week 8 Flask Blog

This project is a complete personal blog built with Flask, SQLite, SQLAlchemy, WTForms, Bootstrap, and blueprints.

## Features

- User authentication with registration, login, logout, and profile editing
- Blog post CRUD with categories, tags, pagination, and search
- Comment system with admin approval and nested replies
- Image uploads for posts
- Contact page and newsletter demo form
- Responsive Bootstrap interface
- Application factory pattern and modular blueprint structure
- Basic automated tests with `pytest`

## Project Structure

```text
week8-flask-blog/
│── app/
│   ├── __init__.py
│   ├── models.py
│   ├── auth/
│   ├── main/
│   ├── posts/
│   ├── comments/
│   └── static/
│── templates/
│── migrations/
│── tests/
│── config.py
│── requirements.txt
│── run.py
│── README.md
└── .gitignore
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python run.py
```

## Database

```bash
flask --app run.py shell
```

```python
from app import db
db.create_all()
```

## Test

```bash
pytest
```

## Deployment Notes

- Set `SECRET_KEY` in production
- Set `DATABASE_URL` for a managed database if needed
- Use a proper WSGI server such as `gunicorn` in production
