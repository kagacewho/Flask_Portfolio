import os
import time
from flask import Flask, request, render_template, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from bson.objectid import ObjectId
from private_data import SECRET_KEY, MONGO_URI, PERMANENT_SESSION_LIFETIME
from extensions import mongo
from logs import log_action
from auth import auth_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['MONGO_URI'] = MONGO_URI
app.config['PERMANENT_SESSION_LIFETIME'] = PERMANENT_SESSION_LIFETIME
app.config['SESSION_REFRESH_EACH_REQUEST'] = False
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'avatars')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

mongo.init_app(app)
app.register_blueprint(auth_bp)

@app.before_request
def check_session_timeout():
    if 'user_id' in session:
        now = time.time()
        last_active = session.get('last_active')
        if last_active and (now - last_active) > 180:
            session.clear()
            flash('Сессия истекла из-за неактивности (3 мин). Войдите снова.', 'warning')
            return redirect(url_for('auth.login'))
        session['last_active'] = now

@app.route('/')
def index():
    users = list(mongo.db.users.find())
    portfolios_data = []
    for user in users:
        portfolio = mongo.db.portfolios.find_one({"user_id": str(user['_id'])})
        portfolios_data.append({
            'username': user['username'],
            'avatar': user.get('avatar_path'),
            'short_info': portfolio.get('short_info', '') if portfolio else ''
        })
    return render_template('main.html', portfolios=portfolios_data)

@app.route('/portfolio/edit', methods=['GET', 'POST'])
def edit_portfolio():
    if 'user_id' not in session:
        flash('Необходима авторизация', 'warning')
        return redirect(url_for('auth.login'))

    user = mongo.db.users.find_one({"_id": ObjectId(session['user_id'])})
    if not user: return redirect(url_for('auth.login'))
    
    portfolio = mongo.db.portfolios.find_one({"user_id": session['user_id']})
    if not portfolio:
        mongo.db.portfolios.insert_one({"user_id": session['user_id'], "short_info": "", "detailed_info": "", "projects": [], "personal_info": ""})
        portfolio = mongo.db.portfolios.find_one({"user_id": session['user_id']})

    if request.method == 'POST':
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename:
                if user.get('avatar_path'):
                    old_path = user['avatar_path'].replace('/', os.sep)
                    if os.path.exists('.' + old_path): os.remove('.' + old_path)
                filename = secure_filename(f"{user['username']}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                mongo.db.users.update_one({"_id": ObjectId(session['user_id'])}, {"$set": {"avatar_path": f'/static/avatars/{filename}'}})

        projects_list = [p.strip() for p in request.form.get('projects', '').split('\n') if p.strip()]
        mongo.db.portfolios.update_one({"user_id": session['user_id']}, {"$set": {"short_info": request.form.get('short_info', ''), "detailed_info": request.form.get('detailed_info', ''), "personal_info": request.form.get('personal_info', ''), "projects": projects_list}})
        log_action(session['username'], 'Обновление портфолио')
        flash('Портфолио сохранено!', 'success')
        return redirect(url_for('my_profile'))

    projects_str = '\n'.join(portfolio.get('projects', []))
    return render_template('portfolio_edit.html', portfolio=portfolio, projects=projects_str, user=user)

@app.route('/portfolio/<username>')
def public_portfolio(username):
    user = mongo.db.users.find_one({"username": username})
    if not user: return render_template('error_404.html'), 404
    portfolio = mongo.db.portfolios.find_one({"user_id": str(user['_id'])})
    if not portfolio: portfolio = {"user_id": str(user['_id']), "short_info": "", "detailed_info": "", "projects": [], "personal_info": ""}
    return render_template('portfolio_public.html', user=user, portfolio=portfolio)

@app.route('/my-profile')
def my_profile():
    if 'user_id' not in session: return redirect(url_for('auth.login'))
    user = mongo.db.users.find_one({"_id": ObjectId(session['user_id'])})
    return redirect(url_for('public_portfolio', username=user['username'])) if user else redirect(url_for('index'))

@app.errorhandler(403)
def forbidden(e): return render_template('error_403.html'), 403
@app.errorhandler(404)
def not_found(e): return render_template('error_404.html'), 404

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000, ssl_context='adhoc')