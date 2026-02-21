# routes/student.py
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User
from models.profile import Profile
from models.student import Student

student_bp = Blueprint('student', __name__, url_prefix='/api/student')

@student_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    identity = get_jwt_identity()
    if identity['role'] != 'student':
        return jsonify({'message': 'Access denied'}), 403

    user = User.query.get(identity['id'])
    if not user:
        return jsonify({'message': 'User not found'}), 404

    profile = Profile.query.filter_by(user_id=user.id).first()
    student = Student.query.filter_by(user_id=user.id).first()

    if not profile or not student:
        return jsonify({'message': 'Profile/Student data missing'}), 404

    return jsonify({
        'full_name': f"{profile.first_name} {profile.last_name}",
        'email': user.email,
        'admission_number': student.admission_number,
        'roll_number': student.roll_number,
        'grade': student.current_grade,
        'status': student.status,
        'last_login': user.last_login.isoformat() if user.last_login else None
    }), 200
