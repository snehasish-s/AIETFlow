from datetime import datetime
from app import db, login_manager, bcrypt
from flask_login import UserMixin


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False, default='')
    role = db.Column(db.String(20), nullable=False, default='student')  # 'student' or 'admin'
    college = db.Column(db.String(150), nullable=False, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    borrow_requests = db.relationship('BorrowRequest', backref='student', lazy=True)

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'


class Hardware(db.Model):
    __tablename__ = 'hardware'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    college = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Available')  # Available / Not Available
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    borrow_requests = db.relationship('BorrowRequest', backref='hardware', lazy=True)

    def __repr__(self):
        return f'<Hardware {self.name}>'


class BorrowRequest(db.Model):
    __tablename__ = 'requests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    hardware_id = db.Column(db.Integer, db.ForeignKey('hardware.id'), nullable=False)
    status = db.Column(db.String(30), nullable=False, default='pending')  # pending / approved / rejected
    borrow_date = db.Column(db.DateTime, default=datetime.utcnow)
    return_date = db.Column(db.DateTime, nullable=True)
    duration_days = db.Column(db.Integer, nullable=False, default=7)
    return_status = db.Column(db.String(30), nullable=False, default='not_returned')  # not_returned / returned
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<BorrowRequest {self.id} - {self.status}>'
