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
        return jsonify({"error": f"Invalid parameters: {', '.join(invalid_params)}"}), 400
    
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

    if start:
        start_date = datetime.fromisoformat(start.replace("Z", "+00:00"))
        cough_table = cough_table.filter(coughDatabase.start >= start_date)
    if end:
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



@api.route('/addData', methods=['POST'])
def create_add():
    data = coughDatabase(
        # request_id = request.json.get('request_id'),
        lab_id = request.json.get('lab_id'),
        status = request.json.get('status')
    )
    db.session.add(data)
    db.session.commit()
    return jsonify(data.to_dict()), 201