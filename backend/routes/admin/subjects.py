# routes/admin/subjects.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import Subject

subjects_bp = Blueprint('subjects', __name__, url_prefix='/api/admin/subjects')

@subjects_bp.route('/add', methods=['POST'])
@jwt_required()
def add_subject():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    if 'name' not in data:
        return jsonify({'message': 'name is required'}), 400

    subject = Subject(
        name=data['name'],
        short_code=data.get('short_code'),
        is_elective=data.get('is_elective', False),
        has_practical=data.get('has_practical', False)
    )
    db.session.add(subject)
    db.session.commit()

    return jsonify({'message': 'Subject created', 'subject_id': subject.id}), 201

@subjects_bp.route('/list', methods=['GET'])
@jwt_required()
def list_subjects():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    subjects = Subject.query.all()
    result = [{
        'id': subject.id,
        'name': subject.name,
        'short_code': subject.short_code,
        'is_elective': subject.is_elective,
        'has_practical': subject.has_practical
    } for subject in subjects]

    return jsonify({'subjects': result}), 200
