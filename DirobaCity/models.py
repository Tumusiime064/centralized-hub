from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Founder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), default="Tumusiime Moses")
    project = db.Column(db.String(100), default="Diroba City - Centralized School Hub")

class SchoolRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    level = db.Column(db.String(10)) # S1 to S6
    subject = db.Column(db.String(50))
    score = db.Column(db.Float)
    term = db.Column(db.String(20))
