import os
import uuid
import tempfile
from flask import Flask, render_template, request, jsonify
from werkzeug.exceptions import RequestEntityTooLarge
from resume_parser import extract_text_from_pdf
from job_search import search_jobs
from job_models import JobSearchRequest, ExperienceLevel
from Pipeline import run_resume_pipeline


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

resume_store = {}
job_store = {}


def to_plain(value):
    """Convert Python/Pydantic objects into JSON-compatible data."""
    if value is None:
        return None

    if hasattr(value, "model_dump"):
        return to_plain(value.model_dump())

    if hasattr(value, "value"):
        return value.value

    if isinstance(value, dict):
        return {str(k): to_plain(v) for k, v in value.items()}

    if isinstance(value, (list, tuple)):
        return [to_plain(item) for item in value]

    if isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


@app.route("/")
def home():
    return render_template("index.html")


# 1. RESUME UPLOAD
@app.route("/api/upload", methods=["POST"])
def upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "Please upload a PDF resume."}), 400

    file = request.files["resume"]

    if not file.filename:
        return jsonify({"error": "No file selected."}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are allowed."}), 400

    # Check PDF file signature
    signature = file.stream.read(5)
    file.stream.seek(0)

    if signature != b"%PDF-":
        return jsonify({"error": "Invalid PDF file."}), 400

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf", delete=False
        ) as temp_file:
            temp_path = temp_file.name

        file.save(temp_path)

        resume_text = extract_text_from_pdf(temp_path)

        if not resume_text.strip():
            return jsonify({"error": "No readable text found in PDF."}), 400

        resume_id = str(uuid.uuid4())
        resume_store[resume_id] = resume_text

        return jsonify({
            "message": "Resume uploaded successfully.",
            "resume_id": resume_id
        }), 200

    except Exception as error:
        return jsonify({"error": str(error)}), 400

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# 2. JOB SEARCH
@app.route("/api/jobs", methods=["POST"])
def get_jobs():
    data = request.get_json(silent=True) or {}

    job_title = data.get("job_title", "").strip()
    location = data.get("location", "India").strip()
    experience = data.get("experience_level") or ""

    if not job_title:
        return jsonify({"error": "Job title is required."}), 400

    try:
        experience_level = None

        if experience and experience.lower() != "any":
            experience_level = ExperienceLevel(experience.lower())

        search_request = JobSearchRequest(
            job_title=job_title,
            location=location or "India",
            experience_level=experience_level,
            remote_only=bool(data.get("remote_only", False))
        )

        result = search_jobs(search_request)

        search_id = str(uuid.uuid4())
        job_store[search_id] = result.jobs

        jobs = [
            to_plain(job)
            for job in result.jobs
        ]

        return jsonify({
            "search_id": search_id,
            "total_jobs": result.total_jobs,
            "jobs": jobs
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        app.logger.exception("Job search failed")
        return jsonify({
            "error": "Job search failed. Please try again."
        }), 500


# 3. RESUME ANALYSIS
@app.route("/api/analyze", methods=["POST"])
def analyze_resume():
    data = request.get_json(silent=True) or {}

    resume_id = data.get("resume_id")
    search_id = data.get("search_id")
    candidate_name = data.get("candidate_name", "").strip()
    job_index = data.get("job_index")
    optimize = bool(data.get("optimize", False))

    if resume_id not in resume_store:
        return jsonify({"error": "Please upload your resume again."}), 400

    if search_id not in job_store:
        return jsonify({"error": "Please search for jobs again."}), 400

    try:
        job_index = int(job_index)
    except (TypeError, ValueError):
        return jsonify({"error": "Please select a valid job."}), 400

    jobs = job_store[search_id]

    if job_index < 0 or job_index >= len(jobs):
        return jsonify({"error": "Selected job does not exist."}), 400

    selected_job = jobs[job_index]

    if not selected_job.job_description.strip():
        return jsonify({
            "error": "Selected job does not have a description."
        }), 400

    try:
        result = run_resume_pipeline(
            resume_text=resume_store[resume_id],
            job_description=selected_job.job_description,
            candidate_name=candidate_name or "Candidate",
            job_title=selected_job.job_title,
            company_name=selected_job.company_name,
            optimize_choice=optimize
        )

        return jsonify(to_plain(result)), 200

    except Exception:
        app.logger.exception("Resume analysis failed")
        return jsonify({
            "error": "AI analysis failed. Please try again."
        }), 500


@app.errorhandler(RequestEntityTooLarge)
def file_too_large(error):
    return jsonify({
        "error": "File size must be less than 10 MB."
    }), 413


if __name__ == "__main__":
    app.run(debug=True)
