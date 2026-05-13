from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')
    avatar_path = db.Column(db.String(256), nullable=True)

class Log(db.Model):
    __bind_key__ = 'logs'
    __tablename__ = 'logs'
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(80), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(20), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    result = db.Column(db.String(100), nullable=False)

class Portfolio(db.Model):
    __bind_key__ = 'portfolios'
    __tablename__ = 'portfolios'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    short_info = db.Column(db.Text, default='')
    detailed_info = db.Column(db.Text, default='')
    projects = db.Column(db.Text, default='[]')
    personal_info = db.Column(db.Text, default='')