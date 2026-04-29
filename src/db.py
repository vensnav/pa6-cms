from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# your classes here
students = db.Table(
    "students",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id")),
    db.Column("course_id", db.Integer, db.ForeignKey("course.id")),
)

instructors = db.Table(
    "instructors",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id")),
    db.Column("course_id", db.Integer, db.ForeignKey("course.id")),
)

class Course(db.Model):
    """Represents a course with assignments, students, and instructors."""
    __tablename__ = "course"
    id = db.Column(db.Integer, primary_key = True)
    code = db.Column(db.String, nullable = False)
    name = db.Column(db.String, nullable = False)
    assignments = db.relationship("Assignment", cascade = "delete")
    
    students = db.relationship(
        "User",
        secondary = students,
        back_populates = "student_courses",
        passive_deletes = True
    )

    instructors = db.relationship(
        "User",
        secondary = instructors,
        back_populates = "instructor_courses",
        passive_deletes = True
    )

    def serialize(self):
        """Returns a dictionary representation of the course with related data."""
        return {
            "id" : self.id,
            "code" : self.code,
            "name" : self.name,
            "assignments" : [a.serialize_no_course() for a in self.assignments],
            "instructors" : [u.serialize_no_courses() for u in self.instructors],
            "students" : [u.serialize_no_courses() for u in self.students], 
        }
    
    def serialize_simple(self):
        """Returns a simplified dictionary representation of the course."""
        return {
            "id" : self.id,
            "code" : self.code,
            "name" : self.name,
        }

class User(db.Model):
    """Represents a user who can be a student or instructor."""
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String, nullable = False)
    netid = db.Column(db.String, nullable = False)
    
    student_courses = db.relationship(
        "Course",
        secondary = students,
        back_populates = "students",
        passive_deletes = True
    )

    instructor_courses = db.relationship(
        "Course",
        secondary = instructors,
        back_populates = "instructors",
        passive_deletes = True
    )

    def serialize(self):
        """Returns a dictionary representation of the user and their courses."""
        courses = self.student_courses + self.instructor_courses
        return {
            "id" : self.id,
            "name" : self.name,
            "netid" : self.netid,
            "courses" : [c.serialize_simple() for c in courses],
        }

    def serialize_no_courses(self):
        """Returns a dictionary representation of the user without courses."""
        return {
            "id" : self.id,
            "name" : self.name,
            "netid" : self.netid,
        }
    
class Assignment(db.Model):
    """Represents an assignment belonging to a course."""
    __tablename__ = "assignment"

    id = db.Column(db.Integer, primary_key = True)
    title = db.Column(db.String, nullable = False)
    due_date = db.Column(db.Integer, nullable = False)

    course_id = db.Column(db.Integer, db.ForeignKey("course.id"))
    course = db.relationship("Course")

    def serialize(self):
        """Returns a dictionary representation of the assignment with its course."""
        return {
            "id" : self.id,
            "title" : self.title,
            "due_date" : self.due_date,
            "course" : self.course.serialize_simple(),
        }

    def serialize_no_course(self):
        """Returns a dictionary representation of the assignment without course."""
        return {
            "id" : self.id,
            "title" : self.title,
            "due_date" : self.due_date,
        }



