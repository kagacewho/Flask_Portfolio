import os
from flask import Blueprint, request, render_template, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from extensions import mongo
from logs import log_action

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            flash('Заполните все поля', 'warning')
            return render_template('login.html')

        user = mongo.db.users.find_one({"username": username})
        if user and check_password_hash(user['password_hash'], password):
            session.permanent = True
            session['user_id'] = str(user['_id'])
            session['username'] = user['username']
            log_action(username, 'Вход в систему')
            flash('Вход выполнен успешно', 'success')
            return redirect(url_for('index'))
        else:
            log_action(username, 'Попытка входа', 'Отказ: неверные данные')
            flash('Неверный логин или пароль', 'danger')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            flash('Заполните обязательные поля', 'warning')
            return render_template('register.html')

        if mongo.db.users.find_one({"username": username}):
            flash('Пользователь уже существует', 'danger')
            return render_template('register.html')

        avatar_path = None
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename:
                filename = secure_filename(f"{username}_{file.filename}")
                os.makedirs('static/avatars', exist_ok=True)
                file.save(os.path.join('static/avatars', filename))
                avatar_path = f'/static/avatars/{filename}'

        new_user = {
            "username": username,
            "password_hash": generate_password_hash(password),
            "avatar_path": avatar_path
        }
        result = mongo.db.users.insert_one(new_user)
        user_id = str(result.inserted_id)

        mongo.db.portfolios.insert_one({
            "user_id": user_id,
            "short_info": "", "detailed_info": "", "projects": [], "personal_info": ""
        })

        log_action(username, 'Регистрация')
        flash('Регистрация успешна! Войдите в систему.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    if 'username' in session:
        log_action(session['username'], 'Выход из системы')
    session.clear()
    return redirect(url_for('auth.login'))