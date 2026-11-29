from flask import Flask, jsonify, render_template, session, redirect, url_for
from config import Config
from database import initialize_database_pool, get_db
from auth import auth_bp
from disaster import disaster_bp
from ai.routes import ai_bp

app = Flask(__name__)
app.config.from_object(Config)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Register authentication routes
app.register_blueprint(auth_bp)
app.register_blueprint(disaster_bp)
app.register_blueprint(ai_bp)

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("auth.login"))

@app.route("/global-monitoring")
def global_monitoring():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("global_monitoring.html")

@app.route("/disaster-alerts")
def disaster_alerts():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("disaster_alerts.html")

@app.route("/risk-analysis")
def risk_analysis():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("risk_analysis.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )

@app.route("/assistant")
def assistant_page():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("assistant.html")

@app.route("/live-map")
def live_map():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template("live_map.html")

@app.route("/emergency-preparedness")
def emergency_preparedness():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template("emergency_preparedness.html")

@app.route("/health")
def health():
    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT DATABASE()")
        result = cursor.fetchone()

        cursor.close()
        db.close()

        return jsonify({
            "application": "NOVA AI",
            "status": "online",
            "database": result[0]
        })
    

    except Exception:
        app.logger.exception("Database health check failed")
        return jsonify({
            "application": "NOVA AI",
            "status": "error",
            "database": "disconnected"
        }), 503


initialize_database_pool()
if __name__ == "__main__":
    
    app.run(host="0.0.0.0", port=5000, debug=False)