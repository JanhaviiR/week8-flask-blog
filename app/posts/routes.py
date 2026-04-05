import secrets
from pathlib import Path

from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from app import db
from app.models import Category, Post, Tag, unique_slug
from app.posts import posts
from app.posts.forms import PostForm


def save_post_image(image_file):
    if not image_file or not image_file.filename:
        return None
    filename = secure_filename(image_file.filename)
    suffix = Path(filename).suffix
    random_name = f"{secrets.token_hex(8)}{suffix}"
    destination = current_app.config["UPLOAD_FOLDER"] / random_name
    image_file.save(destination)
    return random_name


def save_book_file(book_file):
    if not book_file or not book_file.filename:
        return None, None
    filename = secure_filename(book_file.filename)
    suffix = Path(filename).suffix
    random_name = f"{secrets.token_hex(8)}{suffix}"
    destination = current_app.config["BOOK_UPLOAD_FOLDER"] / random_name
    book_file.save(destination)
    return random_name, filename


def sync_tags(post, raw_tags):
    post.tags.clear()
    tag_names = [name.strip() for name in raw_tags.split(",") if name.strip()]
    for tag_name in tag_names:
        tag = Tag.query.filter_by(name=tag_name).first()
        if not tag:
            tag = Tag(name=tag_name, slug=unique_slug(Tag, tag_name))
            db.session.add(tag)
        post.tags.append(tag)


@posts.route("/create", methods=["GET", "POST"])
@login_required
def create():
    form = PostForm()
    form.set_category_choices()
    if form.validate_on_submit():
        post = Post(
            title=form.title.data.strip(),
            slug=unique_slug(Post, form.title.data),
            summary=form.summary.data.strip(),
            content=form.content.data.strip(),
            category_id=form.category.data,
            image_filename=save_post_image(form.image.data),
            author=current_user,
            is_published=True,
        )
        post.book_filename, post.book_original_name = save_book_file(form.book.data)
        sync_tags(post, form.tags.data or "")
        db.session.add(post)
        db.session.commit()
        flash("Post published successfully.", "success")
        return redirect(url_for("posts.detail", slug=post.slug))
    return render_template("posts/edit_post.html", title="New Post", form=form, legend="New Post")


@posts.route("/<string:slug>", methods=["GET"])
def detail(slug):
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.views += 1
    db.session.commit()
    return render_template("posts/post_detail.html", title=post.title, post=post)


@posts.route("/<string:slug>/like", methods=["POST"])
@login_required
def like(slug):
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.likes += 1
    db.session.commit()
    flash("Post liked.", "success")
    return redirect(url_for("posts.detail", slug=post.slug))


@posts.route("/<string:slug>/edit", methods=["GET", "POST"])
@login_required
def edit(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author != current_user and not current_user.is_admin:
        abort(403)
    form = PostForm()
    form.set_category_choices()
    if form.validate_on_submit():
        original_title = post.title
        post.title = form.title.data.strip()
        if original_title != post.title:
            post.slug = unique_slug(Post, post.title)
        post.summary = form.summary.data.strip()
        post.content = form.content.data.strip()
        post.category_id = form.category.data
        if form.image.data:
            post.image_filename = save_post_image(form.image.data)
        if form.book.data:
            post.book_filename, post.book_original_name = save_book_file(form.book.data)
        sync_tags(post, form.tags.data or "")
        db.session.commit()
        flash("Post updated.", "success")
        return redirect(url_for("posts.detail", slug=post.slug))
    if request.method == "GET":
        form.title.data = post.title
        form.summary.data = post.summary
        form.content.data = post.content
        form.category.data = post.category_id
        form.tags.data = ", ".join(tag.name for tag in post.tags)
    return render_template("posts/edit_post.html", title="Edit Post", form=form, legend="Edit Post")


@posts.route("/<string:slug>/delete", methods=["POST"])
@login_required
def delete(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author != current_user and not current_user.is_admin:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash("Post deleted.", "info")
    return redirect(url_for("main.home"))


@posts.route("/seed-demo")
def seed_demo():
    if Category.query.count() == 0:
        for name in ["Web Development", "Python", "Career", "Tutorials", "Productivity"]:
            db.session.add(Category(name=name, slug=unique_slug(Category, name)))
        db.session.commit()
    flash("Default categories are ready.", "success")
    return redirect(url_for("main.home"))
