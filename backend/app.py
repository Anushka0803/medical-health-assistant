
from flask import Flask

from backend.routes.patient import patient_bp
from backend.routes.medicine import medicine_bp
from backend.routes.reminder import reminder_bp
from backend.routes.appointment import appointment_bp
from backend.routes.agent import agent_bp

from backend.services.medicine.scheduler import start_scheduler

from database.db import engine, Base
from database import models


app = Flask(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Register application modules
app.register_blueprint(patient_bp)
app.register_blueprint(medicine_bp)
app.register_blueprint(reminder_bp)
app.register_blueprint(appointment_bp)
app.register_blueprint(agent_bp)


@app.route("/")
def home():
    return "Medical Health Assistant is running!"


if __name__ == "__main__":
    start_scheduler()
    app.run(debug=True, use_reloader=False)
