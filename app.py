"""
app.py — Flask backend for the FitMantra AI application.

Routes:
  GET  /           → Landing / input form
  POST /recommend  → Process form, run NLP + recommendation engine, show results
  GET  /history    → View saved plans (stored in DB)
  POST /clear      → Clear saved history for user
  GET/POST /login  → Login user
  GET/POST /signup → Register user
  GET  /logout     → Logout user
"""

import os, json, uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from model import (
    extract_risk_factors,
    classify_fitness_level,
    get_bmi_category,
    get_bmi_value,
    generate_workout_plan,
    generate_diet_plan,
)

# ─────────────────────────────────────────────
# App Setup
# ─────────────────────────────────────────────

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fitmantra-secret-2024")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = "error"

# ─────────────────────────────────────────────
# Models
# ─────────────────────────────────────────────

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    histories = db.relationship('History', backref='user', lazy=True, cascade="all, delete-orphan")

class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_id = db.Column(db.String(20))
    name = db.Column(db.String(100))
    gender = db.Column(db.String(20))
    location = db.Column(db.String(50))
    diet_type = db.Column(db.String(50))
    goal = db.Column(db.String(50))
    fitness_level = db.Column(db.String(50))
    bmi = db.Column(db.Float)
    warnings_count = db.Column(db.Integer)
    generated_at = db.Column(db.String(50))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

# ─────────────────────────────────────────────
# Routes (Auth)
# ─────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password", "error")
            
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
        
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        
        if User.query.filter_by(email=email).first():
            flash("Email address already exists", "error")
            return redirect(url_for("signup"))
            
        new_user = User(
            email=email,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256')
        )
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for("index"))
        
    return render_template("signup.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# ─────────────────────────────────────────────
# Routes (App)
# ─────────────────────────────────────────────

@app.route("/")
@login_required
def index():
    """Render the main user-input form."""
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
@login_required
def recommend():
    """
    Handle form submission
    """
    try:
        name      = request.form.get("name", "Friend").strip() or "Friend"
        gender    = request.form.get("gender", "Female")
        age       = int(request.form.get("age", 25))
        weight    = float(request.form.get("weight", 70))
        height    = float(request.form.get("height", 170))
        goal      = request.form.get("goal", "fat_loss")
        lifestyle = request.form.get("lifestyle", "moderate")
        location  = request.form.get("location", "Home")
        diet_type = request.form.get("diet_type", "Vegetarian")
        symptoms  = request.form.get("symptoms", "").strip()
    except (ValueError, TypeError) as e:
        return render_template("index.html", error=f"Invalid input: {e}"), 400

    risk_factors  = extract_risk_factors(symptoms)
    fitness_level = classify_fitness_level(age, lifestyle, symptoms)
    bmi_category  = get_bmi_category(weight, height)
    bmi_value     = get_bmi_value(weight, height)

    # Note: Antigravity Logic update overrides parameter dependencies
    workout_result = generate_workout_plan(goal, fitness_level, risk_factors, gender, location)
    diet_result    = generate_diet_plan(goal, risk_factors, bmi_category, diet_type)

    goal_labels = {
        "fat_loss":    "Fat Loss",
        "muscle_gain": "Muscle Gain",
        "stamina":     "Stamina / Endurance",
    }

    context = {
        "name":          name,
        "gender":        gender,
        "age":           age,
        "weight":        weight,
        "height":        height,
        "goal":          goal_labels.get(goal, goal.replace("_", " ").title()),
        "lifestyle":     lifestyle.capitalize(),
        "location":      location,
        "diet_type":     diet_type,
        "symptoms":      symptoms or "None reported",
        "fitness_level": fitness_level.capitalize(),
        "bmi":           bmi_value,
        "bmi_category":  bmi_category.replace("_", " ").capitalize(),
        "risk_factors":  risk_factors,
        "keywords":      ", ".join(risk_factors.get("raw_keywords", [])) or "None",
        "workout_plan":  workout_result["plan"],
        "warnings":      workout_result["warnings"],
        "diet":          diet_result,
        "tips":          workout_result["tips"],
        "generated_at":  datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "plan_id":       str(uuid.uuid4())[:8].upper(),
    }

    new_history = History(
        user_id=current_user.id,
        plan_id=context["plan_id"],
        name=name,
        gender=gender,
        location=location,
        diet_type=diet_type,
        goal=context["goal"],
        fitness_level=fitness_level,
        bmi=bmi_value,
        warnings_count=len(workout_result["warnings"]),
        generated_at=context["generated_at"]
    )
    db.session.add(new_history)
    db.session.commit()

    user_histories = History.query.filter_by(user_id=current_user.id).order_by(History.id.desc()).all()
    if len(user_histories) > 20:
        for to_delete in user_histories[20:]:
            db.session.delete(to_delete)
        db.session.commit()

    return render_template("result.html", **context)


@app.route("/history")
@login_required
def history():
    """Render the plan history page."""
    records = History.query.filter_by(user_id=current_user.id).order_by(History.id.desc()).all()
    return render_template("history.html", records=records)


@app.route("/clear_history", methods=["POST"])
@login_required
def clear_history():
    """Wipe the history for current user."""
    History.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    return redirect(url_for("history"))


@app.route("/api/recommend", methods=["POST"])
def api_recommend():
    """JSON API version of the recommend endpoint."""
    data = request.get_json(force=True)
    try:
        gender    = data.get("gender", "Female")
        age       = int(data.get("age", 25))
        weight    = float(data.get("weight", 70))
        height    = float(data.get("height", 170))
        goal      = data.get("goal", "fat_loss")
        lifestyle = data.get("lifestyle", "moderate")
        location  = data.get("location", "Home")
        diet_type = data.get("diet_type", "Vegetarian")
        symptoms  = data.get("symptoms", "")
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400

    risk_factors  = extract_risk_factors(symptoms)
    fitness_level = classify_fitness_level(age, lifestyle, symptoms)
    bmi_category  = get_bmi_category(weight, height)
    bmi_value     = get_bmi_value(weight, height)
    
    workout_result = generate_workout_plan(goal, fitness_level, risk_factors, gender, location)
    diet_result    = generate_diet_plan(goal, risk_factors, bmi_category, diet_type)

    return jsonify({
        "fitness_level": fitness_level,
        "bmi":           bmi_value,
        "bmi_category":  bmi_category,
        "risk_factors":  risk_factors,
        "workout_plan":  workout_result["plan"],
        "diet_plan":     diet_result,
        "tips":          workout_result["tips"]
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
