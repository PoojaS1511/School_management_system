# routes/admin/classes.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.academic import Class, Section

classes_bp = Blueprint('classes', __name__, url_prefix='/api/admin/classes')

@classes_bp.route('/add', methods=['POST'])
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

@classes_bp.route('/list', methods=['GET'])
@jwt_required()
def list_classes():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    classes = Class.query.all()
    result = [{
        'id': cls.id,
        'name': cls.name,
        'short_name': cls.short_name,
        'level': cls.level,
        'is_active': cls.is_active
    } for cls in classes]

    return jsonify({'classes': result}), 200

@classes_bp.route('/sections/add', methods=['POST'])
@jwt_required()
def add_section():
    identity = get_jwt_identity()
    if identity['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['class_id', 'name']
    if not all(k in data for k in required):
        return jsonify({'message': 'class_id and name required'}), 400

    section = Section(
        class_id=data['class_id'],
        name=data['name'],
        capacity=data.get('capacity', 60),
        class_teacher_id=data.get('class_teacher_id')
    )
    db.session.add(section)
    db.session.commit()

    return jsonify({'message': 'Section created', 'section_id': section.id}), 201
