from datetime import datetime

from flask import current_app
from flask_login import UserMixin
from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager


post_tags = db.Table(
    "post_tags",
    db.Column("post_id", db.Integer, db.ForeignKey("post.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id"), primary_key=True),
)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    bio = db.Column(db.Text, default="Sharing notes on code, life, and learning.")
    profile_image = db.Column(db.String(255), default="default-profile.png")
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship("Post", back_populates="author", lazy="dynamic")
    comments = db.relationship("Comment", back_populates="author", lazy="dynamic")

    @property
    def posts_count(self):
        return self.posts.count()

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.Text, default="")
    posts = db.relationship("Post", back_populates="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"


class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)

    def __repr__(self):
        return f"<Tag {self.name}>"


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False)
    summary = db.Column(db.String(320), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.String(255))
    book_filename = db.Column(db.String(255))
    book_original_name = db.Column(db.String(255))
    is_published = db.Column(db.Boolean, default=True)
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    author = db.relationship("User", back_populates="posts")
    category = db.relationship("Category", back_populates="posts")
    comments = db.relationship(
        "Comment",
        back_populates="post",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    tags = db.relationship("Tag", secondary=post_tags, lazy="subquery", backref="posts")

    @property
    def approved_comments(self):
        return self.comments.filter_by(is_approved=True).order_by(Comment.created_at.asc())

    @property
    def comment_count(self):
        return self.comments.filter_by(is_approved=True).count()

    def image_url(self):
        if self.image_filename:
            return f"images/uploads/{self.image_filename}"
        return "images/default-post.svg"

    def book_url(self):
        if self.book_filename:
            return f"files/books/{self.book_filename}"
        return None

    def __repr__(self):
        return f"<Post {self.title}>"


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text, nullable=False)
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey("comment.id"))
    author = db.relationship("User", back_populates="comments")
    post = db.relationship("Post", back_populates="comments")
    replies = db.relationship(
        "Comment",
        backref=db.backref("parent", remote_side=[id]),
        lazy="dynamic",
    )

    def __repr__(self):
        return f"<Comment {self.id}>"


def unique_slug(model, value):
    base_slug = (
        value.lower()
        .strip()
        .replace("&", "and")
        .replace("'", "")
        .replace(",", "")
        .replace(".", "")
        .replace(" ", "-")
    )
    slug = base_slug
    counter = 2
    while model.query.filter_by(slug=slug).first():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


def dashboard_stats():
    total_posts = Post.query.count()
    total_comments = Comment.query.filter_by(is_approved=True).count()
    total_categories = Category.query.count()
    popular_post = Post.query.order_by(Post.views.desc()).first()
    active_users = (
        db.session.query(User, func.count(Post.id).label("post_count"))
        .outerjoin(Post, Post.user_id == User.id)
        .group_by(User.id)
        .having(func.count(Post.id) > 0)
        .order_by(func.count(Post.id).desc())
        .limit(3)
        .all()
    )
    return {
        "total_posts": total_posts,
        "total_comments": total_comments,
        "total_categories": total_categories,
        "popular_post": popular_post,
        "active_users": active_users,
    }


def seed_categories():
    default_categories = [
        ("Web Development", "Build and ship web apps with confidence."),
        ("Python", "Practical notes, snippets, and backend tips."),
        ("Career", "Lessons from learning, shipping, and growing."),
        ("Tutorials", "Step-by-step walkthroughs for real projects."),
        ("Productivity", "Systems that make side projects sustainable."),
    ]
    if Category.query.count() == 0:
        for name, description in default_categories:
            db.session.add(
                Category(name=name, slug=unique_slug(Category, name), description=description)
            )
        db.session.commit()


def remove_empty_demo_users():
    demo_users = User.query.filter(User.username.in_(["johndoe", "janesmith"])).all()
    removed = False
    for user in demo_users:
        if user.posts.count() == 0 and user.comments.count() == 0:
            db.session.delete(user)
            removed = True
    if removed:
        db.session.commit()


def purge_johndoe_demo_data():
    demo_user = User.query.filter_by(username="johndoe").first()
    if not demo_user:
        return

    demo_posts = demo_user.posts.all()
    for post in demo_posts:
        db.session.delete(post)

    orphan_comments = demo_user.comments.all()
    for comment in orphan_comments:
        db.session.delete(comment)

    db.session.delete(demo_user)
    db.session.commit()
