from flask import abort, flash, redirect, request, url_for
from flask_login import current_user, login_required

from app import db
from app.comments import comments
from app.models import Comment, Post


@comments.route("/add/<string:slug>", methods=["POST"])
@login_required
def add(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    body = (request.form.get("body") or "").strip()
    parent_id = request.form.get("parent_id", type=int)
    if len(body) < 5:
        flash("Comment must be at least 5 characters long.", "danger")
        return redirect(url_for("posts.detail", slug=slug))
    comment = Comment(
        body=body,
        author=current_user,
        post=post,
        parent_id=parent_id,
        is_approved=True,
    )
    db.session.add(comment)
    db.session.commit()
    flash("Comment added successfully.", "success")
    return redirect(url_for("posts.detail", slug=slug))


@comments.route("/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if not current_user.is_admin and comment.author != current_user:
        abort(403)
    slug = comment.post.slug
    db.session.delete(comment)
    db.session.commit()
    flash("Comment deleted.", "info")
    return redirect(url_for("posts.detail", slug=slug))
