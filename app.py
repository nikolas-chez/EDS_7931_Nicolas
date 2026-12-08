
from flask import (
    Flask, render_template, redirect, url_for,
    request, flash, send_file
)
from io import BytesIO
from flask_wtf.csrf import CSRFProtect
from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid

from forms import RegisterForm, LoginForm
from models import db, User, Student

# Research modules
from research.research_pipeline import run_research_pipeline
from research.research_visuals import generate_all_graphs


# ==========================================
# INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__, instance_relative_config=True)


# ==========================================
# CREATE REQUIRED DIRECTORIES
# ==========================================

OUTPUT_DIR = os.path.join(app.root_path, 'outputs')

GRAPH_DIR = os.path.join(
    OUTPUT_DIR, 'static', 'graphs'
)

ANIMATION_DIR = os.path.join(
    OUTPUT_DIR, 'animations'
)

TABLE_DIR = os.path.join(
    OUTPUT_DIR, 'tables'
)

UPLOAD_DIR = os.path.join(
    app.static_folder, 'uploads'
)

os.makedirs(GRAPH_DIR, exist_ok=True)
os.makedirs(ANIMATION_DIR, exist_ok=True)
os.makedirs(TABLE_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

if not app.config['SECRET_KEY']:
    raise RuntimeError(
        "SECRET_KEY environment variable is not set."
    )

app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024

app.config['SQLALCHEMY_DATABASE_URI'] = (
    'sqlite:///' + os.path.join(app.instance_path, 'app.db')
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png'}


# ==========================================
# FILE VALIDATION
# ==========================================

def allowed_file(file):
    if not file or not file.filename:
        return False

    extension = file.filename.rsplit('.', 1)[-1].lower()

    return (
        '.' in file.filename
        and extension in ALLOWED_EXTENSIONS
        and file.mimetype in ALLOWED_MIME_TYPES
    )


# ==========================================
# INITIALIZE EXTENSIONS
# ==========================================

csrf = CSRFProtect(app)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ==========================================
# HOME PAGE
# ==========================================

@app.route('/')
def home():
    return render_template('home.html')


# ==========================================
# ABOUT PAGE
# ==========================================

@app.route('/about')
def about():
    return render_template('about.html')


# ==========================================
# CONTACT PAGE
# ==========================================

@app.route('/contact')
def contact():
    return render_template('contact.html')


# ==========================================
# USER REGISTRATION
# ==========================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
            flash("Email already registered.", "warning")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(
            form.password.data
        )

        user = User(
            email=form.email.data,
            password=hashed_pw
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template(
        'register.html',
        form=form
    )


# ==========================================
# USER LOGIN
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and check_password_hash(
            user.password,
            form.password.data
        ):

            login_user(user)

            flash("Logged in successfully.", "success")

            return redirect(url_for('students'))

        flash("Invalid email or password.", "danger")

    return render_template(
        'login.html',
        form=form
    )


# ==========================================
# USER LOGOUT
# ==========================================

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for('home'))


# ==========================================
# USER PROFILE
# ==========================================

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    if request.method == 'POST':

        display_name = request.form.get(
            'display_name', ''
        ).strip()

        image = request.files.get('profile_image')

        if not display_name:
            flash("Display name is required.", "warning")
            return redirect(url_for('profile'))

        if image and image.filename:

            if not allowed_file(image):
                flash(
                    "Only JPG, JPEG, and PNG images are allowed.",
                    "danger"
                )
                return redirect(url_for('profile'))

            filename = secure_filename(image.filename)

            unique_filename = (
                f"{uuid.uuid4().hex}_{filename}"
            )

            image.save(
                os.path.join(UPLOAD_DIR, unique_filename)
            )

            current_user.image_filename = unique_filename

        current_user.display_name = display_name

        db.session.commit()

        flash("Profile updated successfully!", "success")

        return redirect(url_for('profile'))

    return render_template(
        'profile.html',
        user=current_user
    )


# ==========================================
# RESEARCH DASHBOARD
# ==========================================

@app.route('/dashboard')
@login_required
def dashboard():

    try:

        results = run_research_pipeline()

        graphs = generate_all_graphs(
            results['primary'],
            results['sensitivity']
        )

        return render_template(
            'dashboard.html',
            results=results,
            graphs=graphs
        )

    except Exception as error:

        app.logger.exception(
            "Research dashboard error"
        )

        flash(
            f"Research dashboard error: {error}",
            "danger"
        )

        return render_template(
            'dashboard.html',
            results=None,
            graphs=[]
        )


# ==========================================
# RESEARCH DATASET AND ANALYSIS
# ==========================================

@app.route('/research')
@login_required
def research():

    try:

        results = run_research_pipeline()

        graphs = generate_all_graphs(
            results['primary'],
            results['sensitivity']
        )

        return render_template(
            'research.html',
            results=results,
            graphs=graphs
        )

    except Exception as error:

        app.logger.exception(
            "Research analysis error"
        )

        flash(
            f"Research analysis error: {error}",
            "danger"
        )

        return render_template(
            'research.html',
            results=None,
            graphs=[]
        )


# ==========================================
# EXPORT RESEARCH DATASETS
# ==========================================

@app.route('/export/<dataset_type>')
@login_required
def export_dataset(dataset_type):

    try:

        results = run_research_pipeline()

        if dataset_type == 'primary':

            dataframe = results['primary']

            filename = (
                'NEC602_2024_Primary_Dataset.csv'
            )

        elif dataset_type == 'sensitivity':

            dataframe = results['sensitivity']

            filename = (
                'NEC602_2024_Sensitivity_Dataset.csv'
            )

        else:

            flash("Invalid dataset selected.", "warning")

            return redirect(url_for('research'))

        csv_data = BytesIO()

        csv_data.write(
            dataframe.to_csv(index=False).encode('utf-8')
        )

        csv_data.seek(0)

        return send_file(
            csv_data,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )

    except Exception as error:

        app.logger.exception(
            "Dataset export failed"
        )

        flash(
            f"Dataset export failed: {error}",
            "danger"
        )

        return redirect(url_for('research'))


# ==========================================
# REFRESH RESEARCH ANALYSIS
# ==========================================

@app.route('/run-analysis', methods=['POST'])
@login_required
def run_analysis():

    try:

        results = run_research_pipeline()

        generate_all_graphs(
            results['primary'],
            results['sensitivity']
        )

        flash(
            f"Analysis refreshed successfully! "
            f"{results['analysis']['primary_records']} "
            f"primary records processed.",
            "success"
        )

    except Exception as error:

        app.logger.exception(
            "Research analysis refresh failed"
        )

        flash(
            f"Analysis failed: {error}",
            "danger"
        )

    return redirect(url_for('dashboard'))


# ==========================================
# STUDENT DIRECTORY
# ==========================================

@app.route('/students')
@login_required
def students():

    student_list = Student.query.order_by(
        Student.full_name
    ).all()

    return render_template(
        'students.html',
        students=student_list
    )


# ==========================================
# ADD STUDENT
# ==========================================

@app.route('/add-student', methods=['POST'])
@login_required
def add_student():

    if current_user.role != 'admin':

        flash(
            "Permission denied. Admin access required.",
            "danger"
        )

        return redirect(url_for('students'))

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:

        flash(
            "Please complete all student fields.",
            "warning"
        )

        return redirect(url_for('students'))

    student = Student(
        full_name=name,
        email=email
    )

    db.session.add(student)
    db.session.commit()

    flash("Student added successfully.", "success")

    return redirect(url_for('students'))


# ==========================================
# DELETE STUDENT
# ==========================================

@app.route('/delete-student/<int:id>', methods=['POST'])
@login_required
def delete_student(id):

    if current_user.role != 'admin':

        flash(
            "Permission denied. Admin access required.",
            "danger"
        )

        return redirect(url_for('students'))

    student = Student.query.get_or_404(id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully.", "success")

    return redirect(url_for('students'))


# ==========================================
# CUSTOM 404 ERROR PAGE
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template('404.html'), 404


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == '__main__':

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=False)
# ==========================================
# PROTECTED RESEARCH FILE DELIVERY
# ==========================================

@app.route('/research-file/<path:filename>')
@login_required
def research_file(filename):

    allowed_directories = {
        'graphs': GRAPH_DIR,
        'animations': ANIMATION_DIR,
        'tables': TABLE_DIR
    }

    parts = filename.replace('\\', '/').split('/')

    if len(parts) < 2:
        abort(404)

    category = parts[0]

    if category not in allowed_directories:
        abort(404)

    relative_path = os.path.join(*parts[1:])

    base_directory = os.path.realpath(
        allowed_directories[category]
    )

    file_path = os.path.realpath(
        os.path.join(base_directory, relative_path)
    )

    if os.path.commonpath([base_directory, file_path]) != base_directory:
        abort(404)

    if not os.path.isfile(file_path):
        abort(404)

    return send_file(file_path, conditional=True)

