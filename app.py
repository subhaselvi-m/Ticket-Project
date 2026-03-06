from flask import Flask
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.booking import booking_bp
from routes.tickets import tickets_bp

app = Flask(__name__)
app.secret_key = "secret123"

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(booking_bp)
app.register_blueprint(tickets_bp)

if __name__ == "__main__":
    app.run(debug=True)
