# routes/admin/exams.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import Exam, Subject

exams_bp = Blueprint('exams', __name__, url_prefix='/api/admin/exams')

@exams_bp.route('/add', methods=['POST'])
@jwt_required()
def add_exam():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['subject_id', 'name']
    if not all(k in data for k in required):
        return jsonify({'message': 'subject_id and name required'}), 400

    # Verify subject exists
    if not Subject.query.get(data['subject_id']):
        return jsonify({'message': 'Subject not found'}), 404

    exam = Exam(
        subject_id=data['subject_id'],
        name=data['name'],
        exam_type=data.get('exam_type'),
        max_marks=data.get('max_marks', 100),
        passing_marks=data.get('passing_marks', 33),
        exam_date=data.get('exam_date'),
        academic_year=data.get('academic_year')
    )
    db.session.add(exam)
    db.session.commit()

    return jsonify({'message': 'Exam created', 'exam_id': exam.id}), 201

@exams_bp.route('/list', methods=['GET'])
@jwt_required()
def list_exams():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    exams = db.session.query(Exam, Subject).join(Subject, Exam.subject_id == Subject.id).all()

    result = [{
        'exam_id': exam.id,
        'name': exam.name,
        'exam_type': exam.exam_type,
        'subject_name': subject.name,
        'max_marks': exam.max_marks,
        'passing_marks': exam.passing_marks,
        'exam_date': exam.exam_date.isoformat() if exam.exam_date else None,
        'academic_year': exam.academic_year
    } for exam, subject in exams]

    return jsonify({'exams': result}), 200

@exams_bp.route('/subject/<int:subject_id>', methods=['GET'])
@jwt_required()
def get_subject_exams(subject_id):
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    exams = Exam.query.filter_by(subject_id=subject_id).all()
    result = [{
        'exam_id': exam.id,
        'name': exam.name,
        'exam_type': exam.exam_type,
        'max_marks': exam.max_marks,
        'passing_marks': exam.passing_marks,
        'exam_date': exam.exam_date.isoformat() if exam.exam_date else None
    } for exam in exams]

    return jsonify({'exams': result}), 200
