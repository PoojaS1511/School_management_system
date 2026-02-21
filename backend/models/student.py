# models/student.py
from extensions import db
import datetime

class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'),
                        unique=True, nullable=False)
    
    admission_number = db.Column(db.String(30), unique=True, nullable=False)
    roll_number = db.Column(db.String(20), unique=True)
    current_grade = db.Column(db.String(20), nullable=False)
    academic_year = db.Column(db.Integer, nullable=False,
                              default=datetime.datetime.utcnow().year)
    admission_date = db.Column(db.Date, nullable=False, default=datetime.date.today)
    status = db.Column(db.String(20), nullable=False, default='Active')
    
    father_name = db.Column(db.String(120))
    mother_name = db.Column(db.String(120))
    guardian_name = db.Column(db.String(120))
    guardian_phone = db.Column(db.String(20))
    blood_group = db.Column(db.String(5))
    aadhaar_number = db.Column(db.String(14))
    nationality = db.Column(db.String(50), default='Indian')
    
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
