import os
from db import db, Course, User, Assignment
from flask import Flask, request, jsonify

app = Flask(__name__)
db_filename = "cms.db"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///%s" % db_filename
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ECHO"] = True

db.init_app(app)
with app.app_context():
    db.create_all()

def error(message, code = 400):
    """Returns a JSON error response with a given message and status code."""
    return jsonify({"error" : message}), code

# your routes here
@app.route("/api/courses/", methods = ["GET"])
def get_courses():
    """Returns all courses with assignments, instructors, and students."""
    courses = Course.query.all()
    return jsonify({"courses" : [c.serialize() for c in courses]}), 200

@app.route("/api/courses/", methods = ["POST"])
def create_course():
    """Creates a new course from provided code and name."""
    data = request.get_json(force = True)
    code = data.get("code")
    name = data.get("name")

    if not code or not name:
        return error("Missing code or name", 400)

    course = Course(code = code, name = name)
    db.session.add(course)
    db.session.commit()

    return jsonify(course.serialize()), 201

@app.route("/api/courses/<int:id>/", methods = ["GET"])
def get_course(id):
    """Returns a course by its ID."""
    course = Course.query.get(id)
    if not course:
        return error("Course not found", 404)

    return jsonify(course.serialize()), 200

@app.route("/api/courses/<int:id>/", methods = ["DELETE"])
def delete_course(id):
    """Deletes a course by its ID and returns its data."""
    course = Course.query.get(id)
    if not course:
        return error("Course not found", 404)

    data = course.serialize()
    db.session.delete(course)
    db.session.commit()

    return jsonify(data), 200

@app.route("/api/users/", methods = ["POST"])
def create_user():
    """Creates a new user with a name and netid."""
    data = request.get_json(force = True)
    name = data.get("name")
    netid = data.get("netid")

    if not name or not netid:
        return error("Missing name or netid", 400)

    user = User(name=name, netid=netid)
    db.session.add(user)
    db.session.commit()

    return jsonify(user.serialize()), 201

@app.route("/api/users/<int:id>/", methods = ["GET"])
def get_user(id):
    """Returns a user by ID including all associated courses."""
    user = User.query.get(id)
    if not user:
        return error("User not found", 404)

    return jsonify(user.serialize()), 200

@app.route("/api/courses/<int:id>/add/", methods = ["POST"])
def add_user(id):
    """Adds a user to a course as a student or instructor."""
    course = Course.query.get(id)
    if not course:
        return error("Course not found", 404)

    data = request.get_json(force = True)
    user_id = data.get("user_id")
    role = data.get("type")

    user = User.query.get(user_id)
    if not user:
        return error("User not found", 404)

    if role == "student":
        course.students.append(user)
    elif role == "instructor":
        course.instructors.append(user)
    else:
        return error("Invalid type")

    db.session.commit()
    return jsonify(course.serialize()), 200

@app.route("/api/courses/<int:id>/assignment/", methods = ["POST"])
def create_assignment(id):
    """Creates an assignment for a course with title and due date."""
    course = Course.query.get(id)
    if not course:
        return error("Course not found", 404)

    data = request.get_json(force = True)
    title = data.get("title")
    due_date = data.get("due_date")

    if not title or due_date is None:
        return error("Missing title or due date", 400)

    assignment = Assignment(
        title = title,
        due_date = due_date,
        course = course,
    )

    db.session.add(assignment)
    db.session.commit()

    return jsonify(assignment.serialize()), 201

@app.route("/", methods=["GET"])
def base():
    netid = os.environ.get("NETID")
    return jsonify(f"{netid} was here!"), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
