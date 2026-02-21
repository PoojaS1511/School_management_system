# routes/admin/class_subjects.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import ClassSubject, Class, Subject

class_subjects_bp = Blueprint('class_subjects', __name__, url_prefix='/api/admin/class-subjects')

@class_subjects_bp.route('/assign', methods=['POST'])
@jwt_required()
def assign_subject_to_class():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['class_id', 'subject_id']
    if not all(k in data for k in required):
        return jsonify({'message': 'class_id and subject_id required'}), 400

    # Verify class and subject exist
    if not Class.query.get(data['class_id']):
        return jsonify({'message': 'Class not found'}), 404
    if not Subject.query.get(data['subject_id']):
        return jsonify({'message': 'Subject not found'}), 404

    # Check if already assigned
    existing = ClassSubject.query.filter_by(
        class_id=data['class_id'],
        subject_id=data['subject_id']
    ).first()
    if existing:
        return jsonify({'message': 'Subject already assigned to class'}), 409

    class_subject = ClassSubject(
        class_id=data['class_id'],
        subject_id=data['subject_id'],
        display_order=data.get('display_order', 0)
    )
    db.session.add(class_subject)
    db.session.commit()

    return jsonify({'message': 'Subject assigned to class'}), 201

@class_subjects_bp.route('/class/<int:class_id>', methods=['GET'])
@jwt_required()
def get_class_subjects(class_id):
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    subjects = db.session.query(Subject, ClassSubject).join(
        ClassSubject, Subject.id == ClassSubject.subject_id
    ).filter(ClassSubject.class_id == class_id).all()

    result = [{
        'subject_id': subject.id,
        'name': subject.name,
        'short_code': subject.short_code,
        'display_order': cs.display_order
    } for subject, cs in subjects]

    return jsonify({'subjects': result}), 200


@class_subjects_bp.route('/list', methods=['GET'])
@jwt_required()
def list_assigned_subjects():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    assignments = db.session.query(ClassSubject, Class, Subject).join(
        Class, ClassSubject.class_id == Class.id
    ).join(
        Subject, ClassSubject.subject_id == Subject.id
    ).all()

    result = [{
        'class_id': cs.class_id,
        'class_name': cls.name,
        'subject_id': cs.subject_id,
        'subject_name': subj.name,
        'display_order': cs.display_order
    } for cs, cls, subj in assignments]

    return jsonify({'assignments': result}), 200
