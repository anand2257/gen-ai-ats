
import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from google import genai
import PyPDF2

# ==============================
# CONFIG
# ==============================
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Replace with your key - Keep it safe!
client = genai.Client(api_key="AIzaSyAJrBS2pB1HqOljesaAa9IaqIY7MEvgZgI")

app = Flask(__name__)
CORS(app)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with open(pdf_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "Resume PDF is required"}), 400

    resume_file = request.files["resume"]
    jd_text = request.form.get("job_description")

    if not jd_text:
        return jsonify({"error": "Job description is required"}), 400

    pdf_path = os.path.join(app.config["UPLOAD_FOLDER"], resume_file.filename)
    resume_file.save(pdf_path)
    resume_text = extract_text_from_pdf(pdf_path)
    
    # ONE COMPOSITE PROMPT (Faster and more reliable for parsing)
    prompt = f"""
    You are an expert ATS (Applicant Tracking System). 
    Analyze the following Resume against the Job Description.
    
    RESUME TEXT: {resume_text}
    JOB DESCRIPTION: {jd_text}
    
    Provide your response in this EXACT format:
    ATS_SCORE: [number only 0-100]
    MATCHING_SKILLS: [list matching skills]
    MISSING_SKILLS: [list gaps]
    ADVICE: [list recommendations]
    """
    
    # Using gemini-2.0-flash
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    
    return jsonify({
        "ats_result": response.text
    })

if __name__ == "__main__":
    app.run(debug=True, port=8080)