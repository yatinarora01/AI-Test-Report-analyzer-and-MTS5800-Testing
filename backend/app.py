import os
import socket
import traceback
from scpi_manager import SCPISessionManager
from scpi_workflows import WORKFLOWS
from scpi_engine import run_workflow
from scpi_workflows import WORKFLOWS



from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_pymongo import PyMongo

from parser import parse_file
from ai_engine import analyze_report
from recommender import suggest_action
from report_generator import generate_pdf

# -------------------
# App init
# -------------------
app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
REPORT_FOLDER = "reports"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)

# -------------------
# MongoDB Atlas init
# -------------------
app.config["MONGO_URI"] = "mongodb+srv://yatin:yatin@cluster0.3cs4ony.mongodb.net/ai_test_db"
mongo = PyMongo(app)
reports_col = mongo.db.reports

# -------------------
# Upload & analyze
# -------------------
@app.route("/upload", methods=["POST"])
def upload():
    try:
        file = request.files["file"]
        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)

        text, extra_data = parse_file(path)
        status, fault_type = analyze_report(text)
        recommendation = suggest_action(fault_type)

        report_doc = {
            "filename": file.filename,
            "test_type": "Telecom Test",
            "status": status,
            "fault_type": fault_type,
            "recommendation": recommendation,
            "extra_data": extra_data,
            "created_at": datetime.now(timezone.utc)
        }

        result = reports_col.insert_one(report_doc)
        report_id = str(result.inserted_id)

        pdf_path = generate_pdf(
            filepath=f"reports/Test_Report_{report_id}.pdf",
            report_data={
                "report_id": report_id,
                "filename": file.filename,
                "status": status,
                "fault": fault_type,
                "recommendation": recommendation
            },
            extra_data=extra_data
        )

        return jsonify({
            "status": status,
            "fault_type": fault_type,
            "recommendation": recommendation,
            "report_path": pdf_path,
            "report_id": report_id,
            "extra_data": extra_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------
# Get all reports
# -------------------
@app.route("/reports", methods=["GET"])
def reports():
    data = list(reports_col.find().sort("created_at", -1))
    for d in data:
        d["_id"] = str(d["_id"])
        d["created_at"] = str(d["created_at"])
    return jsonify(data)

# -------------------
# Download PDF
# -------------------
@app.route("/download/<rid>")
def download_report(rid):
    path = f"reports/Test_Report_{rid}.pdf"
    if not os.path.exists(path):
        return jsonify({"error": "Report not found"}), 404
    return send_file(path, as_attachment=True)

# -------------------
# Statistics
# -------------------
@app.route("/stats")
def stats():
    data = list(reports_col.find())
    status_stats = {"PASS": 0, "FAIL": 0}
    faults = {}

    for r in data:
        if r["status"] in status_stats:
            status_stats[r["status"]] += 1
        for f in r["fault_type"].split(","):
            f = f.strip()
            faults[f] = faults.get(f, 0) + 1

    return jsonify({"status": status_stats, "faults": faults})

# -------------------
# Power BI API
# -------------------
@app.route("/powerbi/data")
def powerbi_data():
    data = list(reports_col.find({}, {"_id": 0}))
    for d in data:
        d["created_at"] = str(d["created_at"])
    return jsonify(data)

# -------------------
# 🔌 SCPI DEVICE ENGINE
# -------------------

scpi = SCPISessionManager()

@app.route("/scpi/connect", methods=["POST"])
def scpi_connect():
    try:
        data = request.json
        ip = data["ip"]
        port = data["port"]
        command = data["command"]

        response = scpi.send(ip, port, command)

        return jsonify({
            "status": "connected",
            "response": response
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
    
@app.route("/scpi/workflow", methods=["POST"])
def scpi_workflow():
    try:
        data = request.json
        ip = data["ip"]
        port = data["port"]
        mode = data["mode"]

        if mode not in WORKFLOWS:
            return jsonify({"error": "Invalid workflow"}), 400

        responses = []

        for cmd in WORKFLOWS[mode]:
            resp = scpi.send(ip, port, cmd)
            responses.append(f"> {cmd}\n{resp}")

            if ":SYST:APPL:LAUNch" in cmd:
                time.sleep(30)

        return jsonify({"status": "success", "log": "\n\n".join(responses)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
    
@app.route("/scpi/run_test", methods=["POST"])
def run_test():
    data = request.json
    ip = data["ip"]
    port = data["port"]
    category = data["category"]
    test = data["test"]

    try:
        commands = WORKFLOWS[category][test]
        log = run_workflow(ip, port, commands, min_wait=120)
        return jsonify({"status": "success", "log": log})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/scpi/tests", methods=["GET"])
def list_tests():
    return jsonify(WORKFLOWS)




# -------------------
# Run server
# -------------------
if __name__ == "__main__":
    app.run(debug=True)
