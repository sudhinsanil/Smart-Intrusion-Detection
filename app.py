
from flask import Flask, render_template, request
from flask import jsonify
from threading import Thread
from sids.live_monitor import LiveMonitor
from sids.database import (
    initialize_database,
    get_detections,
    get_dashboard_stats,
    get_detections_by_date,
    get_detection_by_id
)
app = Flask(__name__)
monitor = None
monitor_thread = None

# Initialize the database
initialize_database()

@app.route("/")
def home():
    return dashboard()


@app.route("/detections")
def detections():

    records = get_detections()

    return render_template(
        "detections.html",
        detections=records
    )
    
@app.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats()
    recent_detections = get_detections(limit=5)
    print("DASHBOARD RECORDS:", len(recent_detections))

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_detections=recent_detections
    )
    
@app.route("/start-monitoring",methods=["POST"])
def start_monitoring():

    global monitor, monitor_thread

    if monitor_thread is not None and monitor_thread.is_alive():
        return "Monitoring is already running!"

    monitor = LiveMonitor()

    monitor_thread = Thread(
        target=monitor.start,
        daemon=True
    )

    monitor_thread.start()

    return "Monitoring started successfully!"

@app.route("/stop-monitoring",methods=["POST"])
def stop_monitoring():

    global monitor

    if monitor is None or not monitor.running:
        return "Monitoring is not running!"

    monitor.stop()

    return "Monitoring stop requested successfully!"

@app.route("/live-monitor")
def live_monitor_page():
    return render_template("live_monitor.html")

@app.route("/analytics")
def analytics():

    stats = get_dashboard_stats()

    return render_template(
        "analytics.html",
        stats=stats
    )
    
@app.route("/model")
def model():
    return render_template("model.html")

@app.route("/reports")
def reports():

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    records = []

    if start_date and end_date:
        records = get_detections_by_date(start_date, end_date)

    return render_template(
        "reports.html",
        detections=records,
        start_date=start_date,
        end_date=end_date
    )

@app.route("/settings")
def settings():
    return render_template("settings.html")

@app.route("/detection/<int:detection_id>")
def detection_detail(detection_id):

    detection = get_detection_by_id(detection_id)

    if detection is None:
        return "Detection record not found", 404

    return render_template(
        "detection_detail.html",
        detection=detection
    )

@app.route("/monitor-status")
def monitor_status():

    global monitor

    is_running = monitor is not None and monitor.running

    return jsonify({
        "running": is_running
    })

@app.route("/live-detections")
def live_detections():

    records = get_detections(limit=10)
    print("LIVE API RECORDS:", len(records))

    return jsonify([
        {
            "detected_at": item["detected_at"],
            "source_ip": item["source_ip"],
            "destination_ip": item["destination_ip"],
            "protocol": item["protocol"],
            "prediction": item["prediction"]
        }
        for item in records
    ])


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)