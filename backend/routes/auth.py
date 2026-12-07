
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import SessionLocal
from database.models import User

auth_bp = Blueprint("auth", __name__)


# Registration
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill all fields.")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("auth.register"))

        db = SessionLocal()

        try:
            existing_user = db.query(User).filter_by(email=email).first()

            if existing_user:
                flash("Email is already registered.")
                return redirect(url_for("auth.register"))

            new_user = User(
                name=name,
                email=email,
                password_hash=generate_password_hash(password)
            )

            db.add(new_user)
            db.commit()

            flash("Registration successful! Please login.")
            return redirect(url_for("auth.login"))

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    return render_template("register.html")


# Login
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = SessionLocal()

        try:
            user = db.query(User).filter_by(email=email).first()

            if user and check_password_hash(user.password_hash, password):
                session.clear()
                session["user_id"] = user.user_id
                session["patient_id"] = user.user_id
                session["user_name"] = user.name
                session["user_email"] = user.email
                return redirect(url_for("auth.dashboard"))


            flash("Invalid email or password.")

        finally:
            db.close()

    return render_template("login.html")


# Dashboard
@auth_bp.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    return render_template("dashboard.html")


# Logout
@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


# Profile
@auth_bp.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    user = {
        "name": session.get("user_name", "User"),
        "email": session.get("user_email", "")
    }

    return render_template("profile.html", user=user)