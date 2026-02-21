# app.py
from flask import Flask
from config import Config
from extensions import db, jwt, bcrypt
from routes.auth import auth_bp
from routes.student import student_bp
from routes.admin.students import students_bp
from routes.admin.classes import classes_bp
from routes.admin.subjects import subjects_bp
from routes.admin.class_subjects import class_subjects_bp
from routes.admin.enrollments import enrollments_bp
from routes.admin.exams import exams_bp
from routes.admin.exam_results import exam_results_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(classes_bp)
    app.register_blueprint(subjects_bp)
    app.register_blueprint(class_subjects_bp)
    app.register_blueprint(enrollments_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(exam_results_bp)

    @app.route('/')
    def home():
        return {"message": "School Management API is running"}

    return app

if __name__ == '__main__':
    app = create_app()

    # Optional: create tables if they don't exist (use migrations in production!)
    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5000)
