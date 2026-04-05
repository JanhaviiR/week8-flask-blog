from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from sqlalchemy import text
from pathlib import Path

from config import Config


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"


def create_app(config_class=Config):
    template_dir = Path(__file__).resolve().parent.parent / "templates"
    app = Flask(__name__, template_folder=str(template_dir))
    app.config.from_object(config_class)

    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    app.config["BOOK_UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from app.auth.routes import auth
    from app.comments.routes import comments
    from app.main.routes import main
    from app.posts.routes import posts

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(posts)
    app.register_blueprint(comments)

    with app.app_context():
        ensure_sqlite_columns()

    from app.models import Category, Post, Tag, User

    @app.context_processor
    def inject_site_data():
        try:
            from app.models import Comment

            stats = {
                "total_posts": Post.query.count(),
                "total_comments": Comment.query.filter_by(is_approved=True).count(),
                "total_categories": Category.query.count(),
            }
            active_users = (
                db.session.query(User, func.count(Post.id).label("post_count"))
                .outerjoin(Post, Post.user_id == User.id)
                .group_by(User.id)
                .having(func.count(Post.id) > 0)
                .order_by(func.count(Post.id).desc())
                .limit(3)
                .all()
            )
            popular_post = Post.query.order_by(Post.views.desc()).first()
            categories = Category.query.order_by(Category.name).all()
            tags = Tag.query.order_by(Tag.name).limit(15).all()
        except Exception:
            stats = {"total_posts": 0, "total_comments": 0, "total_categories": 0}
            active_users = []
            popular_post = None
            categories = []
            tags = []
        return {
            "blog_stats": stats,
            "active_users": active_users,
            "popular_post": popular_post,
            "all_categories": categories,
            "all_tags": tags,
        }

    @app.shell_context_processor
    def make_shell_context():
        from app.models import Category, Comment, Post, Tag, User

        return {
            "db": db,
            "User": User,
            "Post": Post,
            "Comment": Comment,
            "Category": Category,
            "Tag": Tag,
        }

    return app


def ensure_sqlite_columns():
    engine = db.engine
    if engine.dialect.name != "sqlite":
        return

    with engine.connect() as connection:
        tables = {row[0] for row in connection.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))}
        if "post" not in tables:
            return

        columns = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(post)"))
        }

        statements = []
        if "book_filename" not in columns:
            statements.append("ALTER TABLE post ADD COLUMN book_filename VARCHAR(255)")
        if "book_original_name" not in columns:
            statements.append("ALTER TABLE post ADD COLUMN book_original_name VARCHAR(255)")

        for statement in statements:
            connection.execute(text(statement))

        if statements:
            connection.commit()
