from flask import current_app, flash, redirect, render_template, request, url_for
from sqlalchemy import or_

from app.main import main
from app.main.forms import ContactForm, NewsletterForm, SearchForm
from app.models import Category, Post, Tag, dashboard_stats, purge_johndoe_demo_data, remove_empty_demo_users, seed_categories


@main.route("/", methods=["GET", "POST"])
def home():
    seed_categories()
    purge_johndoe_demo_data()
    remove_empty_demo_users()
    search_form = SearchForm(request.args)
    newsletter_form = NewsletterForm()
    page = request.args.get("page", 1, type=int)
    query = Post.query.filter_by(is_published=True).order_by(Post.created_at.desc())
    search_term = (request.args.get("q") or "").strip()

    if search_term:
        query = query.filter(
            or_(
                Post.title.ilike(f"%{search_term}%"),
                Post.summary.ilike(f"%{search_term}%"),
                Post.content.ilike(f"%{search_term}%"),
            )
        )

    posts = query.paginate(page=page, per_page=current_app.config["POSTS_PER_PAGE"], error_out=False)
    return render_template(
        "main/home.html",
        title="Home",
        posts=posts,
        search_form=search_form,
        newsletter_form=newsletter_form,
        search_term=search_term,
        stats=dashboard_stats(),
    )


@main.route("/about")
def about():
    return render_template("main/about.html", title="About")


@main.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        flash("Thanks for reaching out. Your message has been recorded locally.", "success")
        return redirect(url_for("main.contact"))
    return render_template("main/contact.html", title="Contact", form=form)


@main.route("/subscribe", methods=["POST"])
def subscribe():
    form = NewsletterForm()
    if form.validate_on_submit():
        flash("You are subscribed to the newsletter demo list.", "success")
    else:
        flash("Enter a valid email to subscribe.", "danger")
    return redirect(request.referrer or url_for("main.home"))


@main.route("/category/<string:slug>")
def category_posts(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    posts = category.posts.order_by(Post.created_at.desc()).all()
    return render_template(
        "main/category.html",
        title=category.name,
        category=category,
        posts=posts,
    )


@main.route("/tag/<string:slug>")
def tag_posts(slug):
    tag = Tag.query.filter_by(slug=slug).first_or_404()
    posts = (
        Post.query.join(Post.tags)
        .filter(Tag.id == tag.id, Post.is_published.is_(True))
        .order_by(Post.created_at.desc())
        .all()
    )
    return render_template("main/tag.html", title=tag.name, tag=tag, posts=posts)
