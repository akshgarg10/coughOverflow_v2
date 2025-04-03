from flask import Blueprint, jsonify, request
from cough_overflow.models import db
from cough_overflow.models.coughDb import coughDatabase
from datetime import datetime
import re

api = Blueprint('api', __name__, url_prefix='/api/v1')

@api.route('/health')
def health():
    return jsonify({"Status":"ok paaji"})


@api.route('/labs/results/<string:lab_id>', methods=['GET'])
def jobs(lab_id):
    cough_table = coughDatabase.query.filter_by(lab_id=lab_id)

    if not cough_table.first():
        return jsonify({"error": "Lab identifier does not correspond to a known lab"}), 404

    allowed_params = {"limit", "offset", "start", "end", "patient_id", "status", "urgent"}
    received_params = set(request.args.keys())

    invalid_params = received_params - allowed_params
    if invalid_params:
        return jsonify({"error": f"Invalid parameters are being passed: {', '.join(invalid_params)}"}), 400
    
    start = request.args.get('start')
    end = request.args.get('end')
    patient_id = request.args.get('patient_id')
    status = request.args.get('status')
    urgent = request.args.get('urgent', type=bool)
    limit = request.args.get('limit', type=int, default=100)
    offset = request.args.get('offset', type=int, default=0)

    if patient_id and not re.fullmatch(r'\d{11}', patient_id):
        return jsonify({"error": "Invalid patient_id. It must be an 11-digit number."}), 400
    
    allowed_status = {"pending", "covid", "h5n1", "healthy", "failed"}

    if status and status not in allowed_status:
        return jsonify ({"error":"extra status is there"}), 400

    RFC3339_REGEX = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$'

    if start:
        if not re.match(RFC3339_REGEX, start):
            return jsonify({"error": "Invalid start date format. Must be in RFC3339 format."}), 400
        start_date = datetime.fromisoformat(start.replace("Z", "+00:00"))
        cough_table = cough_table.filter(coughDatabase.start >= start_date)
    if end:
        if not re.match(RFC3339_REGEX, end):
            return jsonify({"error": "Invalid end date format. Must be in RFC3339 format."}), 400
        end_date = datetime.fromisoformat(end.replace("Z", "+00:00"))
        cough_table = cough_table.filter(coughDatabase.end <= end_date)
    if patient_id:
        cough_table = cough_table.filter(coughDatabase.patient_id==patient_id)
    if status:
        cough_table = cough_table.filter(coughDatabase.status==status)
    if urgent:
        cough_table = cough_table.filter(coughDatabase.urgent == urgent)

    cough_table = cough_table.limit(limit).offset(offset)
    results = cough_table.all()
    return jsonify([result.to_dict() for result in results]), 200


@api.route('/labs/results/<string:lab_id>/summary', methods=['GET'])
def getSummary(lab_id):
    summary_data = coughDatabase.query.filter_by(lab_id=lab_id)
    if not summary_data.first():
        return jsonify({"error": "Lab identifier does not correspond to a known lab"}), 404
    
    allowed_params = {"start", "end"}
    received_params = set(request.args.keys())

    invalid_params = received_params - allowed_params
    if invalid_params:
        return jsonify({"error": f"Invalid parameters are being passed: {', '.join(invalid_params)}"}), 400
    
    RFC3339_REGEX = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$'

    start = request.args.get('start')
    end = request.args.get('end')

    if start:
        if not re.match(RFC3339_REGEX, start):
            return jsonify({"error": "Invalid start date format. Must be in RFC3339 format."}), 400
        start_date = datetime.fromisoformat(start.replace("Z", "+00:00"))
        summary_data = summary_data.filter(coughDatabase.start >= start_date)

    if end:
        if not re.match(RFC3339_REGEX, end):
            return jsonify({"error": "Invalid end date format. Must be in RFC3339 format."}), 400
        end_date = datetime.fromisoformat(end.replace("Z", "+00:00"))
        summary_data = summary_data.filter(coughDatabase.end <= end_date)

    result={
        "lab_id": lab_id,
        "pending": summary_data.filter_by(status="pending").count(),
        "covid": summary_data.filter_by(status="covid").count(),
        "h5n1": summary_data.filter_by(status="h5n1").count(),
        "healthy": summary_data.filter_by(status="healthy").count(),
        "failed": summary_data.filter_by(status="failed").count(),
        "urgent": summary_data.filter_by(urgent=True).count(),
        "generated_at": datetime.utcnow().isoformat() + "Z"
    }
    return jsonify (result), 200

# @api.route('/labs', methods=['GET'])
# def getData():


@api.route('/patients/results/<string:patient_id>', methods=['GET'])
def getData(patient_id):
    if patient_id and not re.fullmatch(r'\d{11}', patient_id):
        return jsonify({"error": "Invalid patient_id. It must be an 11-digit number."}), 400
    
    cough_table = coughDatabase.query.filter_by(patient_id = patient_id)
    start = request.args.get('start')
    end = request.args.get('end')
    status = request.args.get('status')
    urgent = request.args.get('urgent', type=bool)

    if not cough_table.first():
        return jsonify({"error": "Patient identifier does not correspond to a known patient"}), 404

    allowed_params = {"start", "end", "status", "urgent"}
    received_params = set(request.args.keys())

    invalid_params = received_params - allowed_params
    if invalid_params:
        return jsonify({"error": f"Invalid parameters are being passed: {', '.join(invalid_params)}"}), 400

    RFC3339_REGEX = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$'
    if start:
        if not re.match(RFC3339_REGEX, start):
            return jsonify({"error": "Invalid start date format. Must be in RFC3339 format."}), 400
        start_date = datetime.fromisoformat(start.replace("Z", "+00:00"))
        cough_table = cough_table.filter(coughDatabase.start >= start_date)
    if end:
        if not re.match(RFC3339_REGEX, end):
            return jsonify({"error": "Invalid end date format. Must be in RFC3339 format."}), 400
        end_date = datetime.fromisoformat(end.replace("Z", "+00:00"))
        cough_table = cough_table.filter(coughDatabase.end <= end_date)

    allowed_status = {"pending", "covid", "h5n1", "healthy", "failed"}

    if status and status not in allowed_status:
        return jsonify ({"error":"extra status is there"}), 400
    
    if status:
        cough_table = cough_table.filter(coughDatabase.status==status)
    if urgent:
        cough_table = cough_table.filter(coughDatabase.urgent == urgent)

    results = cough_table.all()
    return jsonify([result.to_dict() for result in results]), 200


@api.route('/addData', methods=['POST'])
def create_add():
    data = coughDatabase(
        # request_id = request.json.get('request_id'),
        lab_id = request.json.get('lab_id'),
        status = request.json.get('status'),
        patient_id = request.json.get('patient_id')
        
    )
    db.session.add(data)
    db.session.commit()
    return jsonify(data.to_dict()), 201