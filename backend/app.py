from flask import Flask, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///comments.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, nullable=False)
    author = db.Column(db.String(120), nullable=False)
    body = db.Column(db.String(300), nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "task_id": self.task_id,
            "author": self.author,
            "body": self.body,
            "created_at": str(self.created_at)
        }


# FIX for Flask 3.0 – before_first_request removed
db_initialized = False

@app.before_request
def init_db():
    global db_initialized
    if not db_initialized:
        db.create_all()
        db_initialized = True


@app.route("/tasks/<int:task_id>/comments", methods=["GET"])
def get_comments(task_id):
    comments = Comment.query.filter_by(task_id=task_id).all()
    return jsonify([c.to_dict() for c in comments])


@app.route("/tasks/<int:task_id>/comments", methods=["POST"])
def add_comment(task_id):
    data = request.get_json()
    if not data or "author" not in data or "body" not in data:
        return jsonify({"error": "Missing fields"}), 400

    new_comment = Comment(
        task_id=task_id,
        author=data["author"],
        body=data["body"]
    )
    db.session.add(new_comment)
    db.session.commit()

    return jsonify(new_comment.to_dict()), 201


@app.route("/tasks/<int:task_id>/comments/<int:comment_id>", methods=["PUT"])
def edit_comment(task_id, comment_id):
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        abort(404)

    data = request.get_json()
    if "body" in data:
        comment.body = data["body"]
    if "author" in data:
        comment.author = data["author"]

    db.session.commit()
    return jsonify(comment.to_dict())


@app.route("/tasks/<int:task_id>/comments/<int:comment_id>", methods=["DELETE"])
def delete_comment(task_id, comment_id):
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        abort(404)

    db.session.delete(comment)
    db.session.commit()
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
