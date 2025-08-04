import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# veritabanı
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.Integer, nullable=False, default=0) # 0=User, 1=Admin

# yardımcı fonksiyonlar
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def is_admin():
    return current_user.is_authenticated and current_user.user_type == 1

# route -sayfa
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Hatalı kullanıcı adı veya şifre!', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # IDOR Zafiyeti: Kullanıcıdan gelen user_type doğrudan alınıyor.
        user_type = int(request.form.get('user_type', 0))
        new_user = User(username=request.form['username'], password=request.form['password'], user_type=user_type)
        db.session.add(new_user)
        db.session.commit()
        flash('Kayıt başarılı! Lütfen giriş yapın.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

#server açma
@app.route('/start_server', methods=['POST'])
@login_required
def start_server():
    # adminse direkt yönlendir
    if is_admin():
        return redirect(url_for('dashboard'))

    safe_command="java -Xmx1024M -jar server.jar nogui"

    flash(f"Komut çalıştırıldı: {safe_command}", "success")
    return redirect(url_for('dashboard'))

# zaafiyetli fonksiyon
@app.route('/admin/server_manager', methods=['GET', 'POST'])
@login_required
def server_manager():
    if not is_admin():
        flash('Bu sayfaya erişim yetkiniz yok!', 'error')
        return redirect(url_for('dashboard'))

    default_command = "java -Xmx1024M -jar server.jar nogui"
    output = None
    if request.method == 'POST':
        startup_command = request.form.get('startup_command')
        # KOMUT ENJEKSİYONU ZAFİYETİ
        output = f"Konsol çıktısı:\n\n$ {startup_command}\n"
        output += os.popen(startup_command).read()
    return render_template('server_manager.html', default_command=default_command, output=output)

# çıkış
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)