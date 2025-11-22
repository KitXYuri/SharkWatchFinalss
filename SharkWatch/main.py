from flask import Flask, render_template, request, redirect, session, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
import os
# FIX: Changed from relative import (.shark_data) to absolute import (shark_data)
from shark_data import SHARK_DATA 

app = Flask(__name__)
# Set a strong secret key for session management
app.secret_key = os.environ.get('SECRET_KEY', 'aries_vincent_secret') 

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "Sharkwatch.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ----------------------------------------------------
# DATABASE MODELS
# ----------------------------------------------------

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    posts = db.relationship('Post', backref='author', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Post(db.Model):
    __tablename__ = 'post'
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# NEW SHARK MODEL
class Shark(db.Model):
    __tablename__ = 'shark'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    scientific_name = db.Column(db.String(150), unique=True, nullable=False)
    family = db.Column(db.String(100), nullable=False)
    max_size_meters = db.Column(db.Float)
    max_weight_kg = db.Column(db.Float)
    diet = db.Column(db.Text)
    habitat = db.Column(db.Text)
    status = db.Column(db.String(50))
    fact = db.Column(db.Text)
    image_url_path = db.Column(db.String(255)) 
    
    def __repr__(self):
        return f'<Shark {self.name}>'

    def to_dict(self):
        """Converts the Shark object to a dictionary, including a fully generated image URL."""
        return {
            'id': self.id,
            'name': self.name,
            'scientificName': self.scientific_name, # Changed key to match JS camelCase
            'family': self.family,
            'maxSizeMeters': self.max_size_meters, # Changed key to match JS camelCase
            'maxWeightKg': self.max_weight_kg,   # Changed key to match JS camelCase
            'diet': self.diet,
            'habitat': self.habitat,
            'status': self.status,
            'fact': self.fact,
            'imageUrl': url_for('static', filename=self.image_url_path) # Changed key to match JS camelCase
        }

# ----------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------

def initialize_sharks():
    """Populates the Shark table if it is currently empty."""
    if Shark.query.count() == 0:
        for data in SHARK_DATA:
            # Create a Shark object from the dictionary data
            shark = Shark(
                name=data['name'],
                scientific_name=data['scientific_name'],
                family=data['family'],
                max_size_meters=data['max_size_meters'],
                max_weight_kg=data['max_weight_kg'],
                diet=data['diet'],
                habitat=data['habitat'],
                status=data['status'],
                fact=data['fact'],
                image_url_path=data['image_url_path']
            )
            db.session.add(shark)
        db.session.commit()
        print(f"Database populated with {len(SHARK_DATA)} shark species.")

# ----------------------------------------------------
# FLASK ROUTES
# ----------------------------------------------------

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template('SharkWatch Home.HTML')

# --- NEW ROUTE TO RENDER GREETING PAGE ---
@app.route('/greeting')
def greeting_page():
    """Renders the greeting.html template for a successful registration/tracking start."""
    # Note: Flask will look for 'greeting.html' in your 'templates' folder.
    return render_template('greeting.html')

@app.route('/api/sharks', methods=['GET'])
def get_sharks():
    """API endpoint to retrieve all shark data in JSON format."""
    sharks = Shark.query.all()
    # Convert list of Shark objects to a list of dictionaries
    shark_list = [shark.to_dict() for shark in sharks]
    return jsonify(shark_list)

# (All other existing routes: dashboard, login, register, logout, post, delete_post)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    # Retrieve user and posts as before
    user = User.query.filter_by(username=session['username']).first()
    posts = Post.query.filter_by(user_id=user.id).all()
    
    return render_template('dashboard.html', username=session['username'], posts=posts)

@app.route('/login', methods=['POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            # Pass an error message to the template
            return render_template('SharkWatch Home.HTML', login_error="Invalid username or password.")


@app.route('/register', methods=['POST'])
def register():
    if request.method == 'POST':
        username = request.form['new_username']
        password = request.form['new_password']
        user = User.query.filter_by(username=username).first()
        if user:
            return render_template('SharkWatch Home.HTML', error="Username already exists.")
        else:
            new_user = User(username=username)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            session['username'] = username
            # --- MODIFIED REDIRECT TO USE THE NEW FLASK ROUTE ---
            # Now redirects to the Flask route that renders 'greeting.html'
            return redirect(url_for('greeting_page')) 
            # ----------------------------------------------------

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/post', methods=['POST'])
def post():
    if 'username' not in session:
        return redirect(url_for('index'))

    content = request.form['content']
    user = User.query.filter_by(username=session['username']).first()
    new_post = Post(content=content, user_id=user.id)
    db.session.add(new_post)
    db.session.commit()

    return redirect(url_for('dashboard'))

@app.route('/post/delete/<int:post_id>')
def delete_post(post_id):
    if 'username' not in session:
        return redirect(url_for('index'))

    post = Post.query.get(post_id)
    user = User.query.filter_by(username=session['username']).first()
    
    # Simple authorization check
    if post and post.user_id == user.id:
        db.session.delete(post)
        db.session.commit()

    return redirect(url_for('dashboard'))


# ----------------------------------------------------
# APPLICATION ENTRY POINT
# ----------------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        # Create all tables (User, Post, and the new Shark table)
        db.create_all() 
        # Populate the Shark table with data if it's empty
        initialize_sharks() 
    app.run(debug=True)