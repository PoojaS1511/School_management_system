# routes/admin_academic.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db, bcrypt
from models.student import Student
from models.profile import Profile
from models.user import User
from models.academic import Class, Section, StudentSectionEnrollment

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/add-student', methods=['POST'])
@jwt_required()
def add_student():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['email', 'password', 'first_name', 'last_name', 'admission_number', 'current_grade']
    if not all(k in data for k in required):
        return jsonify({'message': 'Missing required fields'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email exists'}), 409

    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(email=data['email'], password_hash=hashed, role='student')
    db.session.add(user)
    db.session.flush()

    profile = Profile(
        user_id=user.id,
        first_name=data['first_name'],
        last_name=data['last_name'],
        phone=data.get('phone'),
        address=data.get('address'),
        date_of_birth=data.get('date_of_birth')
    )
    db.session.add(profile)

    student = Student(
        user_id=user.id,
        admission_number=data['admission_number'],
        roll_number=data.get('roll_number'),
        current_grade=data['current_grade'],
        father_name=data.get('father_name'),
        mother_name=data.get('mother_name'),
        guardian_name=data.get('guardian_name'),
        guardian_phone=data.get('guardian_phone'),
        # ... add more fields as needed
    )
    db.session.add(student)
    db.session.commit()

    return jsonify({'message': 'Student created', 'student_id': student.id}), 201


@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def admin_dashboard():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    students = db.session.query(Student, Profile).join(Profile, Student.user_id == Profile.user_id).all()

    result = [{
        'student_id': s.id,
        'full_name': f"{p.first_name} {p.last_name}",
        'grade': s.current_grade,
        'admission_number': s.admission_number,
        'status': s.status
    } for s, p in students]

    return jsonify({'students': result}), 200


@admin_bp.route('/add-class', methods=['POST'])
@jwt_required()
def add_class():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    if 'name' not in data:
        return jsonify({'message': 'name is required'}), 400

    cls = Class(
        name=data['name'],
        short_name=data.get('short_name'),
        level=data.get('level')
    )
    db.session.add(cls)
    db.session.commit()

    return jsonify({'message': 'Class created', 'class_id': cls.id}), 201


@admin_bp.route('/enroll-student', methods=['POST'])
@jwt_required()
def enroll_student():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['student_id', 'section_id']
    if not all(k in data for k in required):
        return jsonify({'message': 'student_id and section_id required'}), 400

    enrollment = StudentSectionEnrollment(
        student_id=data['student_id'],
        section_id=data['section_id']
    )
    db.session.add(enrollment)
    db.session.commit()

    return jsonify({'message': 'Student enrolled'}), 201
