# models/academic.py
from extensions import db
import datetime

class Class(db.Model):
    __tablename__ = 'classes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    short_name = db.Column(db.String(20))
    level = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Section(db.Model):
    __tablename__ = 'sections'
    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(30), nullable=False)
    capacity = db.Column(db.SmallInteger, default=60)
    class_teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    short_code = db.Column(db.String(15), unique=True)
    is_elective = db.Column(db.Boolean, default=False)
    has_practical = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class ClassSubject(db.Model):
    __tablename__ = 'class_subjects'
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id', ondelete='CASCADE'), primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), primary_key=True)
    display_order = db.Column(db.SmallInteger, default=0)

class StudentSectionEnrollment(db.Model):
    __tablename__ = 'student_section_enrollments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id', ondelete='CASCADE'), nullable=False)
    academic_year = db.Column(db.Integer, nullable=False, default=datetime.datetime.utcnow().year)
    enrolled_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    left_at = db.Column(db.DateTime)

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    exam_type = db.Column(db.String(30))
    academic_year = db.Column(db.Integer, nullable=False, default=datetime.datetime.utcnow().year)
    max_marks = db.Column(db.SmallInteger, nullable=False, default=100)
    passing_marks = db.Column(db.SmallInteger, default=33)
    exam_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class ExamResult(db.Model):
    __tablename__ = 'exam_results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', ondelete='CASCADE'), nullable=False)
    marks_obtained = db.Column(db.Numeric(6,2))
    grade = db.Column(db.String(5))
    remarks = db.Column(db.Text)
    evaluated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
