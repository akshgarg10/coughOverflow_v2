from flask import Blueprint, jsonify, request
from cough_overflow.models import db
from cough_overflow.models.coughDb import coughDatabase
from datetime import datetime
import re
import subprocess
from tempfile import NamedTemporaryFile
import os
import base64
from io import BytesIO
from PIL import Image
import uuid

api = Blueprint('api', __name__, url_prefix='/api/v1')


@api.route('/health')
def health():
    return jsonify({"Status":"ok "})


@api.route('/labs/results/<string:lab_id>', methods=['GET'])
def jobs(lab_id):
    try:
        cough_table = coughDatabase.query.filter_by(lab_id=lab_id)

        # if lab_id not in valid_labs:
        #         return jsonify({"error": "Lab identifier does not correspond to a known lab"}), 404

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
        # urgent = request.args.get('urgent', type=bool)
        urgent = request.args.get('urgent')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)

        if limit <= 0 or limit > 1000:
                return jsonify({"error": "Limit must be between 1 and 1000"}), 400
        if offset < 0:
                return jsonify({"error": "Offset must be non-negative"}), 400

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
        if urgent is not None:
            urgent = urgent.lower() == "true"
            cough_table = cough_table.filter(coughDatabase.urgent == urgent)

        cough_table = cough_table.limit(limit).offset(offset)
        results = cough_table.all()
        if not results:
            return jsonify({"message": "No results found for the specified criteria."}), 200
        formatted_results = [{
                "request_id": result.request_id,
                "lab_id": result.lab_id,
                "patient_id": result.patient_id,
                "result": result.status,
                "urgent": result.urgent,
                "created_at": result.created_at.strftime('%Y-%m-%dT%H:%M:%SZ') if result.created_at else None,
                "updated_at": result.updated_at.strftime('%Y-%m-%dT%H:%M:%SZ') if result.updated_at else None
            } for result in results]

        return jsonify(formatted_results), 200
    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500



@api.route('/labs/results/<string:lab_id>/summary', methods=['GET'])
def getSummary(lab_id):
    try:

        # if lab_id not in valid_labs:
        #     return jsonify({"error": "Lab identifier does not correspond to a known lab"}), 404
        
        summary_data = coughDatabase.query.filter_by(lab_id=lab_id)
        if summary_data.count() == 0:
            return jsonify({"error": "No results found for the given lab ID"}), 404
        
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
        
        generated_at_2 = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        

        result={
            "lab_id": lab_id,
            "pending": summary_data.filter_by(status="pending").count(),
            "covid": summary_data.filter_by(status="covid").count(),
            "h5n1": summary_data.filter_by(status="h5n1").count(),
            "healthy": summary_data.filter_by(status="healthy").count(),
            "failed": summary_data.filter_by(status="failed").count(),
            "urgent": summary_data.filter_by(urgent=True).count(),
            "generated_at": generated_at_2
        }
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500

@api.route('/labs', methods=['GET'])
def getLabs():
    try:
        labs = db.session.query(coughDatabase.lab_id).distinct().all()
        
        lab_identifiers = [lab[0] for lab in labs]

        return jsonify(lab_identifiers), 200

    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500


@api.route('/patients/results>', methods=['GET'])
def getData():
    try:
        patient_id = request.args.get('patient_id')
    
        if not patient_id:
            return jsonify({"error": "patient id is required"}), 400
        
        if patient_id and not re.fullmatch(r'\d{11}', patient_id):
            return jsonify({"error": "Invalid patient_id. It must be an 11-digit number."}), 400
        
        cough_table = coughDatabase.query.filter_by(patient_id=patient_id)
        start = request.args.get('start')
        end = request.args.get('end')
        status = request.args.get('status')
        urgent = request.args.get('urgent', type=bool)

        if not cough_table.first():
            return jsonify({"error": "Patient identifier does not correspond to a known patient"}), 404

        allowed_params = {"patient_id", "start", "end", "status", "urgent"}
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
        
        formatted_results = [{
            "request_id": result.request_id,
            "lab_id": result.lab_id,
            "patient_id": result.patient_id,
            "result": result.status,
            "urgent": result.urgent,
            "created_at": result.created_at.strftime('%Y-%m-%dT%H:%M:%SZ') if result.created_at else None,
            "updated_at": result.updated_at.strftime('%Y-%m-%dT%H:%M:%SZ') if result.updated_at else None
        } for result in results]

        return jsonify(formatted_results), 200

    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500


@api.route('/analysis', methods=['GET'])
def getAnalysis():
    try:
        request_id = request.args.get('request_id')
        if not request_id:
            return jsonify({"error": "request_id is required"}), 400
        
        try:
            uuid.UUID(request_id)
        except ValueError:
            return jsonify({"error": "Invalid request_id format"}), 404

        analysis = coughDatabase.query.filter_by(request_id=request_id).first()
        if not analysis:
            return jsonify({"error": "Analysis request identifier does not correspond to any submitted analysis requests."}), 404

        result = {
            "request_id": analysis.request_id,
            "lab_id": analysis.lab_id,
            "patient_id": analysis.patient_id,
            "result": analysis.status,
            "urgent": analysis.urgent,
            "created_at": analysis.created_at.strftime('%a, %d %b %Y %H:%M:%S GMT'),
            "updated_at": analysis.updated_at.strftime('%a, %d %b %Y %H:%M:%S GMT')
        }
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500


@api.route('/analysis', methods=['POST'])
def imgPost():
    try:
        patient_id = request.args.get('patient_id')
        lab_id = request.args.get('lab_id')
        urgent = request.args.get('urgent', type=bool, default=False)
        
        if not patient_id:
            return jsonify({
                "error": "missing_patient_id",
                "detail": "Patient ID is required"
            }), 400
        if not re.fullmatch(r'\d{11}', patient_id):
            return jsonify({"error": "invalid_patient_id"}), 400
        if not lab_id:
            return jsonify({"error": "missing_lab_id"}), 400
        
        if not request.is_json:
            return jsonify({"error": "Image data is required"}), 400

        if not request.json or 'image' not in request.json:
            return jsonify({"error": "Image data is required"}), 400

        image_data = request.json.get('image')
        if not image_data:
            return jsonify({"error": "Image data is required"}), 400

        if lab_id not in valid_labs:
            return jsonify({"error": "invalid_lab_id"}), 400
        
        if image_data.startswith('data:image/jpeg;base64,'):
            image_data = image_data.replace('data:image/jpeg;base64,', '')

        try:
            image_bytes = base64.b64decode(image_data)
        except Exception:
            return jsonify({"error": "Invalid image data"}), 400

        image_size = len(image_bytes)
        if image_size < 4096:  # 4KB
            return jsonify({
                "error": "image_size",
                "detail": f"Image was too small (<4KB). Uploaded image size was {image_size} bytes."
            }), 400
        if image_size > 153600:  # 150KB
            return jsonify({
                "error": "image_size",
                "detail": f"Image was too large (>150KB). Uploaded image size was {image_size} bytes."
            }), 400

        filename = f"/tmp/{uuid.uuid4()}.jpg"
        with open(filename, "wb") as f:
            f.write(image_bytes)

        result = subprocess.run(
            [
                "./overflowengine",
                "--input", filename,
                "--output", "/app/output.txt"
            ],
            capture_output=True,
            text=True,
            timeout=10
        )
        # "--input", "/app/images/covid-19-5.jpg"
        # ./overflowengine --input ./images/covid-19-5.jpg --output ./output_location.txt

        # Read the output data from the container's output file
        with open("/app/output.txt", "r") as output_file:
            output_data = output_file.read().strip()
            if output_data == "covid-19":
                output_data = "covid"
        # return jsonify({"analysis_result": output_data}), 200

        data = coughDatabase(
            request_id=str(uuid.uuid4()),
            lab_id=lab_id,
            patient_id=patient_id,
            status=output_data,
            urgent=urgent,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.session.add(data)
        db.session.commit()
        
        return jsonify({
            "id": data.request_id,
            "lab_id": data.lab_id,
            "patient_id": data.patient_id,
            "result": data.status,
            "urgent": data.urgent,
            "created_at": data.created_at.strftime('%a, %d %b %Y %H:%M:%S GMT'),
            "updated_at": data.updated_at.strftime('%a, %d %b %Y %H:%M:%S GMT')
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "An unknown error occurred"}), 500

@api.route('/analysis', methods=['PUT'])
def update_lab():
    try:
        request_id = request.args.get('request_id')
        lab_id = request.args.get('lab_id')
        if not request_id:
            return jsonify({"error": "request_id is required."}), 400
        if not lab_id:
            return jsonify({"error": "lab_id is required."}), 400
        
        try:
            uuid.UUID(request_id)
        except ValueError:
            return jsonify({"error": "Invalid request_id format."}), 404

        analysis_job = coughDatabase.query.filter_by(request_id=request_id).first()
        if not analysis_job:
            return jsonify({"error": "Analysis request identifier does not correspond to any submitted analysis requests."}), 404

        if lab_id not in valid_labs:
            return jsonify({"error": "Invalid lab identifier."}), 400

        analysis_job.lab_id = lab_id
        analysis_job.updated_at = datetime.utcnow()
        db.session.commit()

        response = {
            "request_id": analysis_job.request_id,
            "lab_id": analysis_job.lab_id,
            "patient_id": analysis_job.patient_id,
            "result": analysis_job.status,
            "urgent": analysis_job.urgent,
            "created_at": analysis_job.created_at.strftime('%a, %d %b %Y %H:%M:%S GMT'),
            "updated_at": analysis_job.updated_at.strftime('%a, %d %b %Y %H:%M:%S GMT')
        }
        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": "An unknown error occurred"}), 500
    

# @api.route('/addData', methods=['POST'])
# def create_add():
#     data = coughDatabase(
#         # request_id = request.json.get('request_id'),
#         lab_id = request.json.get('lab_id'),
#         status = request.json.get('status'),
#         patient_id = request.json.get('patient_id')
#     )
#     db.session.add(data)
#     db.session.commit()
#     return jsonify(data.to_dict()), 201


valid_labs = {
    "4CT24811", "4CT41211", "4CT41221", "4CT41231", "4CT41232", "4CT41651",
    "4CT42131", "4CT42132", "4CT42133", "4CT42134", "4CT42801", "4CT42851",
    "4CT42852", "4CT42853", "4CT43111", "4CT45151", "4CT45521", "4CT45811",
    "4CT46601", "ACL24851", "ACL40121", "ACL40131", "ACL40191", "ACL40201",
    "ACL40691", "ACL41141", "ACL41151", "ACL41221", "ACL42071", "ACL42151",
    "ACL42161", "ACL42162", "ACL42163", "ACL42171", "ACL42231", "ACL42801",
    "ACL45091", "ACL45092", "ACL45561", "ACL45581", "ACL45582", "HAC26021",
    "QHD40011", "QML40671", "QML41011", "QML41201", "QML41202", "QML41203",
    "QML45701", "QML45702", "QML45703", "QML45704", "QML46551", "QML46552",
    "QML46701", "QML46702", "QML46703", "QML47001", "QML47002", "QML47011",
    "QML47012", "QML47401", "QML47402", "QML47403", "QML47404", "QML47405",
    "QML48021", "QML48022", "QML48121", "QML48122", "QML48123", "QML48201",
    "QML48251", "QML48601", "QML48771", "QML48791", "SNP40011", "SNP40651",
    "SNP43051", "SNP45701"
}