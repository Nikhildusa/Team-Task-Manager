from flask import Flask, render_template, request, redirect, flash, jsonify, abort
from models import db, User, Project, Task, ActivityLog
from config import Config
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def get_request_data():
    return request.get_json() if request.is_json else request.form


def api_error(message, status=400):
    return jsonify({'error': message}), status


# ---------- HOME ----------
@app.route('/')
def home():
    return redirect('/login')


# ---------- AUTH ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        form = get_request_data()
        if User.query.filter_by(email=form['email']).first():
            flash('Email already registered')
            return redirect('/register')

        if form['role'] not in ['Admin', 'Member']:
            flash('Invalid role selected')
            return redirect('/register')

        user = User(
            name=form['name'],
            email=form['email'],
            password=generate_password_hash(form['password']),
            role=form['role']
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful. Please log in.')
        return redirect('/login')
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        form = get_request_data()
        user = User.query.filter_by(email=form['email']).first()
        if user and check_password_hash(user.password, form['password']):
            login_user(user)
            return redirect('/dashboard')
        flash('Invalid credentials')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')


# ---------- DASHBOARD ----------
@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'Member':
        tasks = Task.query.filter_by(assigned_to=current_user.id).all()
    else:
        tasks = Task.query.all()

    total = len(tasks)
    completed = len([t for t in tasks if t.status == 'Done'])
    pending = len([t for t in tasks if t.status != 'Done'])
    overdue = len([t for t in tasks if t.deadline and t.deadline < datetime.now() and t.status != 'Done'])

    return render_template('dashboard.html',
                           total=total,
                           completed=completed,
                           pending=pending,
                           overdue=overdue)


# ---------- PROJECT ----------
@app.route('/create_project', methods=['GET', 'POST'])
@login_required
def create_project():
    if current_user.role != 'Admin':
        abort(403)

    if request.method == 'POST':
        project = Project(
            name=request.form['name'],
            created_by=current_user.id
        )
        db.session.add(project)
        db.session.commit()
        flash('Project created successfully')
        return redirect('/projects')

    return render_template('projects/create_project.html')


@app.route('/projects')
@login_required
def projects():
    return render_template('projects/project_list.html',
                           projects=Project.query.all())


# ---------- TASK ----------
@app.route('/tasks')
@login_required
def tasks():
    if current_user.role == 'Member':
        tasks = Task.query.filter_by(assigned_to=current_user.id).all()
    else:
        tasks = Task.query.all()

    return render_template('tasks/task_list.html', tasks=tasks)


@app.route('/create_task', methods=['GET', 'POST'])
@login_required
def create_task():
    if current_user.role != 'Admin':
        abort(403)

    if request.method == 'POST':
        form = get_request_data()
        try:
            assigned_to = int(form['assigned_to'])
            project_id = int(form['project_id'])
        except (TypeError, ValueError):
            flash('Invalid project or user selection')
            return redirect('/create_task')

        assignee = User.query.get(assigned_to)
        project = Project.query.get(project_id)
        if not assignee or not project:
            flash('Assigned user or project does not exist')
            return redirect('/create_task')

        task = Task(
            title=form['title'],
            description=form.get('description', ''),
            priority=form['priority'],
            deadline=datetime.strptime(form['deadline'], '%Y-%m-%d') if form.get('deadline') else None,
            assigned_to=assigned_to,
            project_id=project_id
        )
        db.session.add(task)

        log = ActivityLog(message=f"{current_user.name} created task '{task.title}'")
        db.session.add(log)

        db.session.commit()
        flash('Task created successfully')
        return redirect('/tasks')

    return render_template('tasks/create_task.html',
                           users=User.query.all(),
                           projects=Project.query.all())


@app.route('/update_task_page/<int:id>', methods=['GET', 'POST'])
@login_required
def update_task_page(id):
    task = Task.query.get_or_404(id)

    if current_user.role == 'Member' and task.assigned_to != current_user.id:
        abort(403)

    if request.method == 'POST':
        form = get_request_data()
        task.status = form['status']

        log = ActivityLog(message=f"{current_user.name} updated task '{task.title}' to {task.status}")
        db.session.add(log)

        db.session.commit()
        flash('Task status updated successfully')
        return redirect('/tasks')

    return render_template('tasks/update_task.html', task=task)


# ---------- ACTIVITY ----------
@app.route('/activity')
@login_required
def activity():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template('activity/activity_log.html', logs=logs)


# ---------- API ----------
@app.route('/api/projects', methods=['GET', 'POST'])
@login_required
def api_projects():
    if request.method == 'GET':
        projects = Project.query.all()
        return jsonify([{'id': p.id, 'name': p.name, 'created_by': p.created_by} for p in projects])

    if current_user.role != 'Admin':
        return api_error('Admin access required', 403)

    data = get_request_data()
    name = data.get('name')
    if not name:
        return api_error('Project name is required')

    project = Project(name=name, created_by=current_user.id)
    db.session.add(project)
    db.session.commit()
    return jsonify({'id': project.id, 'name': project.name}), 201


@app.route('/api/tasks', methods=['GET', 'POST'])
@login_required
def api_tasks():
    if request.method == 'GET':
        if current_user.role == 'Member':
            tasks = Task.query.filter_by(assigned_to=current_user.id).all()
        else:
            tasks = Task.query.all()
        return jsonify([{
            'id': t.id,
            'title': t.title,
            'status': t.status,
            'priority': t.priority,
            'deadline': t.deadline.strftime('%Y-%m-%d') if t.deadline else None,
            'assigned_to': t.assigned_to,
            'project_id': t.project_id
        } for t in tasks])

    if current_user.role != 'Admin':
        return api_error('Admin access required', 403)

    data = get_request_data()
    title = data.get('title')
    assigned_to = data.get('assigned_to')
    project_id = data.get('project_id')
    priority = data.get('priority')

    if not title or not assigned_to or not project_id or not priority:
        return api_error('Missing required task fields')

    try:
        assigned_to = int(assigned_to)
        project_id = int(project_id)
    except ValueError:
        return api_error('Invalid assigned_to or project_id')

    if not User.query.get(assigned_to) or not Project.query.get(project_id):
        return api_error('Assigned user or project not found', 404)

    deadline = None
    if data.get('deadline'):
        try:
            deadline = datetime.strptime(data['deadline'], '%Y-%m-%d')
        except ValueError:
            return api_error('Invalid deadline format. Use YYYY-MM-DD')

    task = Task(
        title=title,
        description=data.get('description', ''),
        priority=priority,
        deadline=deadline,
        assigned_to=assigned_to,
        project_id=project_id
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({'id': task.id, 'title': task.title}), 201


@app.route('/api/tasks/<int:id>', methods=['GET', 'PUT'])
@login_required
def api_task_detail(id):
    task = Task.query.get_or_404(id)
    if current_user.role == 'Member' and task.assigned_to != current_user.id:
        return api_error('Access denied', 403)

    if request.method == 'GET':
        return jsonify({
            'id': task.id,
            'title': task.title,
            'status': task.status,
            'priority': task.priority,
            'deadline': task.deadline.strftime('%Y-%m-%d') if task.deadline else None,
            'assigned_to': task.assigned_to,
            'project_id': task.project_id
        })

    data = get_request_data()
    if 'status' not in data:
        return api_error('Status is required')

    task.status = data['status']
    db.session.commit()
    log = ActivityLog(message=f"{current_user.name} updated task '{task.title}' to {task.status}")
    db.session.add(log)
    db.session.commit()
    return jsonify({'id': task.id, 'status': task.status})


# ---------- INIT ----------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)