from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(50))
    approved = db.Column(db.Boolean, default=False)

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    amount_paid = db.Column(db.Float)
    payment_proof = db.Column(db.String(200))
    requirements_met = db.Column(db.Boolean, default=False)
    approved_by_clinical = db.Column(db.Boolean, default=False)
    approved_by_accounts = db.Column(db.Boolean, default=False)
    approved_by_principal = db.Column(db.Boolean, default=False)


class Requirement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    intake = db.Column(db.String(50), nullable=False)  # e.g., "2025 Jan Intake"
    active = db.Column(db.Boolean, default=True)
