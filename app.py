from flask import Flask, render_template
from flask_login import LoginManager, login_required, current_user
from config import Config
from models import db, User
from auth import auth

# ✅ CREATE APP FIRST
app = Flask(__name__)
app.config.from_object(Config)

# ✅ INIT DATABASE
db.init_app(app)

# ✅ LOGIN MANAGER
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ✅ REGISTER BLUEPRINTS
app.register_blueprint(auth)

# ✅ ROUTES COME AFTER app IS CREATED
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if not current_user.approved:
        return "Account pending approval"

    return render_template(
        'dashboard.html',
        role=current_user.role
    )

# ✅ RUN APP LAST
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
