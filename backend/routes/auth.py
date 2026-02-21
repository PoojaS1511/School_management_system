# routes/auth.py
from flask import Blueprint, request, jsonify
from extensions import db, bcrypt, jwt
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.user import User
from models.profile import Profile
import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'message': 'Email and password required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return jsonify({'message': 'Invalid credentials'}), 401

    user.last_login = datetime.datetime.utcnow()
    db.session.commit()

    token = create_access_token(identity={'id': user.id, 'role': user.role})

    return jsonify({
        'token': token,
        'role': user.role,
        'redirect': f'/{user.role}/dashboard'
    }), 200


@auth_bp.route('/admin/create-user', methods=['POST'])
@jwt_required()
def admin_create_user():
    current = get_jwt_identity()
    if current['role'] != 'admin':
        return jsonify({'message': 'Admin only'}), 403

    data = request.get_json()
    required = ['email', 'password', 'role', 'first_name', 'last_name']
    if not all(k in data for k in required):
        return jsonify({'message': 'Missing required fields'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 409

    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(
        email=data['email'],
        password_hash=hashed,
        role=data['role']
    )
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
    db.session.commit()

    return jsonify({'message': 'User created', 'user_id': user.id}), 201


@auth_bp.route('/init-admin', methods=['GET'])
def init_admin():
    from models.user import User
    from extensions import db, bcrypt

    if User.query.filter_by(email='admin@gmail.com').first():
        return {"message": "Admin already exists"}

    hashed = bcrypt.generate_password_hash("admin123").decode('utf-8')

    admin = User(
        email='admin@gmail.com',
        password_hash=hashed,
        role='admin'
    )

    db.session.add(admin)
    db.session.commit()

    return {"message": "Admin initialized"}
