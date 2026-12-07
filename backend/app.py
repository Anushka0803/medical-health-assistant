
from flask import Flask, render_template

from backend.chatbot.routes import chatbot_bp

from backend.routes.patient import patient_bp
from backend.routes.medicine import medicine_bp
from backend.routes.reminder import reminder_bp
from backend.routes.appointment import appointment_bp
from backend.routes.agent import agent_bp
from backend.routes.auth import auth_bp

from backend.services.medicine.scheduler import start_scheduler

from database.db import engine, Base
from database import models


from backend.medical_report_analyzer.app import report_bp

app = Flask(__name__)
app.register_blueprint(report_bp, url_prefix="/report-analyzer")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

app.secret_key = "medical_health_assistant_secret_key"

# Create database tables
Base.metadata.create_all(bind=engine)

# Register Chatbot module
app.register_blueprint(chatbot_bp)

# Register Patient module
app.register_blueprint(patient_bp)

# Register Medicine module
app.register_blueprint(medicine_bp)

# Register Reminder module
app.register_blueprint(reminder_bp)

# Register Appointment module
app.register_blueprint(appointment_bp)

# Register Agentic AI module
app.register_blueprint(agent_bp)

# Register Authentication module
app.register_blueprint(auth_bp)


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Health Check
@app.route("/health")
def health():
    return "Medical Health Assistant is running!"


if __name__ == "__main__":

    start_scheduler()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
