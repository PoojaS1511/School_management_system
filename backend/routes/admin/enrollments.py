# routes/admin/enrollments.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import StudentSectionEnrollment, Section
from models.student import Student
from models.profile import Profile

enrollments_bp = Blueprint('enrollments', __name__, url_prefix='/api/admin/enrollments')

@enrollments_bp.route('/enroll', methods=['POST'])
@jwt_required()
def enroll_student():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['student_id', 'section_id']
    if not all(k in data for k in required):
        return jsonify({'message': 'student_id and section_id required'}), 400

    # Verify student and section exist
    if not Student.query.get(data['student_id']):
        return jsonify({'message': 'Student not found'}), 404
    if not Section.query.get(data['section_id']):
        return jsonify({'message': 'Section not found'}), 404

    enrollment = StudentSectionEnrollment(
        student_id=data['student_id'],
        section_id=data['section_id'],
        academic_year=data.get('academic_year')
    )
    db.session.add(enrollment)
    db.session.commit()

    return jsonify({'message': 'Student enrolled'}), 201

@enrollments_bp.route('/section/<int:section_id>/students', methods=['GET'])
@jwt_required()
def get_section_students(section_id):
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    students = db.session.query(Student, Profile, StudentSectionEnrollment).join(
        Profile, Student.user_id == Profile.user_id
    ).join(
        StudentSectionEnrollment, Student.id == StudentSectionEnrollment.student_id
    ).filter(StudentSectionEnrollment.section_id == section_id).all()

    result = [{
        'student_id': s.id,
        'full_name': f"{p.first_name} {p.last_name}",
        'admission_number': s.admission_number,
        'roll_number': s.roll_number,
        'enrolled_at': e.enrolled_at.isoformat() if e.enrolled_at else None
    } for s, p, e in students]

    return jsonify({'students': result}), 200
