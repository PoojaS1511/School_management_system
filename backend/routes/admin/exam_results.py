# routes/admin/exam_results.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import ExamResult, Exam
from models.student import Student
from models.profile import Profile

exam_results_bp = Blueprint('exam_results', __name__, url_prefix='/api/admin/exam-results')

@exam_results_bp.route('/add', methods=['POST'])
@jwt_required()
def add_exam_result():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['student_id', 'exam_id', 'marks_obtained']
    if not all(k in data for k in required):
        return jsonify({'message': 'student_id, exam_id, and marks_obtained required'}), 400

    # Verify student and exam exist
    if not Student.query.get(data['student_id']):
        return jsonify({'message': 'Student not found'}), 404
    if not Exam.query.get(data['exam_id']):
        return jsonify({'message': 'Exam not found'}), 404

    # Check if result already exists
    existing = ExamResult.query.filter_by(
        student_id=data['student_id'],
        exam_id=data['exam_id']
    ).first()
    if existing:
        return jsonify({'message': 'Result already exists for this student and exam'}), 409

    result = ExamResult(
        student_id=data['student_id'],
        exam_id=data['exam_id'],
        marks_obtained=data['marks_obtained'],
        grade=data.get('grade'),
        remarks=data.get('remarks')
    )
    db.session.add(result)
    db.session.commit()

    return jsonify({'message': 'Exam result added', 'result_id': result.id}), 201

@exam_results_bp.route('/exam/<int:exam_id>', methods=['GET'])
@jwt_required()
def get_exam_results(exam_id):
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    results = db.session.query(ExamResult, Student, Profile).join(
        Student, ExamResult.student_id == Student.id
    ).join(
        Profile, Student.user_id == Profile.user_id
    ).filter(ExamResult.exam_id == exam_id).all()

    result_list = [{
        'result_id': result.id,
        'student_id': student.id,
        'student_name': f"{p.first_name} {p.last_name}",
        'admission_number': student.admission_number,
        'marks_obtained': float(result.marks_obtained) if result.marks_obtained else None,
        'grade': result.grade,
        'remarks': result.remarks,
        'evaluated_at': result.evaluated_at.isoformat() if result.evaluated_at else None
    } for result, student, p in results]

    return jsonify({'results': result_list}), 200

@exam_results_bp.route('/student/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student_results(student_id):
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    results = db.session.query(ExamResult, Exam).join(
        Exam, ExamResult.exam_id == Exam.id
    ).filter(ExamResult.student_id == student_id).all()

    result_list = [{
        'result_id': result.id,
        'exam_id': exam.id,
        'exam_name': exam.name,
        'exam_type': exam.exam_type,
        'subject_id': exam.subject_id,
        'marks_obtained': float(result.marks_obtained) if result.marks_obtained else None,
        'max_marks': exam.max_marks,
        'grade': result.grade,
        'remarks': result.remarks,
        'evaluated_at': result.evaluated_at.isoformat() if result.evaluated_at else None
    } for result, exam in results]

    return jsonify({'results': result_list}), 200


@exam_results_bp.route('/list', methods=['GET'])
@jwt_required()
def list_exam_results():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    results = db.session.query(ExamResult, Exam, Student, Profile).join(
        Exam, ExamResult.exam_id == Exam.id
    ).join(
        Student, ExamResult.student_id == Student.id
    ).join(
        Profile, Student.user_id == Profile.user_id
    ).all()

    result_list = [{
        'result_id': result.id,
        'exam_id': exam.id,
        'exam_name': exam.name,
        'student_id': student.id,
        'student_name': f"{p.first_name} {p.last_name}",
        'marks_obtained': float(result.marks_obtained) if result.marks_obtained else None,
        'grade': result.grade,
        'remarks': result.remarks
    } for result, exam, student, p in results]

    return jsonify({'results': result_list}), 200
