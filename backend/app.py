
from flask import Flask
from chatbot.routes import chatbot_bp

app = Flask(__name__)

# Register AI Health Chatbot
app.register_blueprint(chatbot_bp)


@app.route("/")
def home():
    return "Medical Health Assistant is running!"


if __name__ == "__main__":
    app.run(debug=True)
