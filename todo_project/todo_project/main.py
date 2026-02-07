from flask import Flask,render_template,request,flash,redirect,url_for
from models import db,User,Task
from flask_bcrypt import Bcrypt  
from flask_login import LoginManager,login_user,logout_user,login_required,current_user
from datetime import datetime

app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='mysql+mysqlconnector://root:Ravi%402612@localhost:3306/todo'
db.init_app(app)
app.secret_key='secret' 
bcrypt=Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get_or_404(user_id)

@app.route('/',methods=['GET','POST'])
def home():
    if request.method== 'POST':
        name=request.form.get('name','')
        email=request.form.get('email','')
        password=request.form.get('password','')
        check_email=User.query.filter_by(email=email).first()
        if check_email:
            return render_template('login.html',message='email is already present')
        else:
            user=User(name=name,email=email,password=bcrypt.generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            return redirect(url_for('login'))
    return render_template('home.html')

@app.route('/login',methods = ['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email','')
        password = request.form.get('password','')
        user = User.query.filter_by(email=email).first()
        if user:
            if bcrypt.check_password_hash(user.password,password):
                login_user(user)
                flash('You were successfully logged in')
                return redirect(url_for('dashboard'))
            else:
                flash('password incorrect')
                return redirect(url_for('login'))
        else:
            flash('no account found')
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/dashboard/', methods=['GET', 'POST'])
@login_required 
def dashboard():

    if request.method == 'POST':
        task_name = request.form.get('task_name', '')
        task_desc = request.form.get('task_desc', '')
        comp_date = request.form.get('com_date', '')

        prio = request.form.get('prio', '')
        cato = request.form.get('cato', '')

        task = Task(
            task_name=task_name,
            task_desc=task_desc,
            com_date=comp_date,
            rel_user=current_user.id 
        )

        if prio:
            task.priority = prio
        if cato:
            task.cato = cato

        db.session.add(task)
        db.session.commit()
        return redirect(url_for('dashboard'))

    task = Task.query.filter_by(rel_user=current_user.id).all()

    dt = datetime.now().strftime("%Y-%m-%dT%H:%M") 
    return render_template('dashboard.html', today_date=dt, tasks=task)

@app.route('/profile/')
@login_required 
def profile(): 
    return render_template('profile.html')

@app.route('/logout/')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))
if __name__ == '__main__':
    app.run(debug=True)