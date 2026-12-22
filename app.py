
import os
import re
from io import BytesIO
from xml.sax.saxutils import escape

from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename

from PyPDF2 import PdfReader
from docx import Document

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx"}


# Technical skills database
SKILLS = [
    "python",
    "java",
    "c++",
    "javascript",
    "html",
    "css",
    "flask",
    "django",
    "react",
    "node.js",
    "sql",
    "mysql",
    "mongodb",
    "sqlite",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "data science",
    "data analysis",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "git",
    "github",
    "docker",
    "aws",
    "cloud computing",
    "excel",
    "power bi",
    "tableau",
    "communication",
    "problem solving"
]


# Check allowed file formats
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Extract text from PDF or DOCX
def extract_resume_text(file_path, extension):

    if extension == "pdf":
        reader = PdfReader(file_path)

        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    document = Document(file_path)

    return "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )


# Calculate text similarity
def calculate_match_score(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        return 0

    vectorizer = TfidfVectorizer(stop_words="english")

    try:
        vectors = vectorizer.fit_transform([
            resume_text,
            job_description
        ])

        similarity = cosine_similarity(
            vectors[0],
            vectors[1]
        )[0][0]

        return round(similarity * 100, 2)

    except ValueError:
        return 0


# Extract skills from text
def extract_skills(text):

    found_skills = []

    text = text.lower()

    for skill in SKILLS:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills


# Analyze resume and job description
def analyze_skills(resume_text, job_description):

    resume_skills = extract_skills(resume_text)

    required_skills = extract_skills(job_description)

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    matched_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    return (
        resume_skills,
        required_skills,
        matched_skills,
        missing_skills
    )


# Generate resume improvement suggestions
def generate_suggestions(missing_skills):

    suggestions = []

    if missing_skills:

        for skill in missing_skills:

            suggestions.append(
                f"Consider learning {skill} and adding a relevant "
                "project or practical experience to your resume."
            )

    else:

        suggestions.append(
            "Your resume includes all the recognized skills from "
            "the job description. Continue strengthening your skills "
            "with practical projects."
        )

    return suggestions


# Analyze resume strength
def analyze_resume_strength(required_skills, matched_skills):

    if not required_skills:
        return 0, "Insufficient information"

    percentage = round(
        (len(matched_skills) / len(required_skills)) * 100,
        2
    )

    if percentage >= 80:
        strength = "Excellent"

    elif percentage >= 60:
        strength = "Good"

    elif percentage >= 40:
        strength = "Average"

    else:
        strength = "Needs Improvement"

    return percentage, strength


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Resume analysis
@app.route("/analyze", methods=["POST"])
def analyze():

    if "resume" not in request.files:
        return "No resume uploaded."

    resume = request.files["resume"]

    job_description = request.form.get(
        "job_description", ""
    )

    if resume.filename == "":
        return "Please select a resume."

    if not allowed_file(resume.filename):
        return "Only PDF and DOCX files are supported."

    if not job_description.strip():
        return "Please enter a job description."

    filename = secure_filename(resume.filename)

    extension = filename.rsplit(".", 1)[1].lower()

    os.makedirs(
        app.config["UPLOAD_FOLDER"],
        exist_ok=True
    )

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    resume.save(file_path)

    # Extract resume text
    resume_text = extract_resume_text(
        file_path,
        extension
    )

    # Calculate text similarity
    match_score = calculate_match_score(
        resume_text,
        job_description
    )

    # Extract and compare skills
    (
        resume_skills,
        required_skills,
        matched_skills,
        missing_skills
    ) = analyze_skills(
        resume_text,
        job_description
    )

    # Generate improvement suggestions
    suggestions = generate_suggestions(
        missing_skills
    )

    # Analyze resume strength
    strength_percentage, resume_strength = analyze_resume_strength(
        required_skills,
        matched_skills
    )

    return render_template(
        "result.html",
        resume_text=resume_text,
        job_description=job_description,
        match_score=match_score,
        resume_skills=resume_skills,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        suggestions=suggestions,
        strength_percentage=strength_percentage,
        resume_strength=resume_strength
    )


# Download PDF analysis report
@app.route("/download-report", methods=["POST"])
def download_report():

    # Receive analysis details from the results page
    match_score = request.form.get("match_score", "0")
    strength_percentage = request.form.get(
        "strength_percentage", "0"
    )
    resume_strength = request.form.get(
        "resume_strength", "Not available"
    )

    matched_skills = request.form.getlist("matched_skills")
    missing_skills = request.form.getlist("missing_skills")
    required_skills = request.form.getlist("required_skills")
    suggestions = request.form.getlist("suggestions")

    # Create PDF in memory
    pdf_buffer = BytesIO()

    pdf = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    content = []

    # Report title
    content.append(
        Paragraph(
            "AI Resume Analyzer - Analysis Report",
            styles["Title"]
        )
    )

    content.append(Spacer(1, 20))

    # Scores
    content.append(
        Paragraph("Resume Matching Score", styles["Heading2"])
    )

    content.append(
        Paragraph(
            f"{escape(match_score)}%",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 12))

    content.append(
        Paragraph("Resume Strength Analysis", styles["Heading2"])
    )

    content.append(
        Paragraph(
            f"{escape(strength_percentage)}% - "
            f"{escape(resume_strength)}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    # Matched skills
    content.append(
        Paragraph("Matching Skills", styles["Heading2"])
    )

    if matched_skills:
        skill_items = [
            ListItem(Paragraph(escape(skill), styles["Normal"]))
            for skill in matched_skills
        ]

        content.append(
            ListFlowable(skill_items, bulletType="bullet")
        )
    else:
        content.append(
            Paragraph("No matching skills found.", styles["Normal"])
        )

    content.append(Spacer(1, 15))

    # Missing skills
    content.append(
        Paragraph("Missing Skills", styles["Heading2"])
    )

    if missing_skills:
        skill_items = [
            ListItem(Paragraph(escape(skill), styles["Normal"]))
            for skill in missing_skills
        ]

        content.append(
            ListFlowable(skill_items, bulletType="bullet")
        )
    else:
        content.append(
            Paragraph("No missing skills detected.", styles["Normal"])
        )

    content.append(Spacer(1, 15))

    # Required skills
    content.append(
        Paragraph("Job Required Skills", styles["Heading2"])
    )

    if required_skills:
        skill_items = [
            ListItem(Paragraph(escape(skill), styles["Normal"]))
            for skill in required_skills
        ]

        content.append(
            ListFlowable(skill_items, bulletType="bullet")
        )
    else:
        content.append(
            Paragraph("No recognized required skills.", styles["Normal"])
        )

    content.append(Spacer(1, 15))

    # Suggestions
    content.append(
        Paragraph("Resume Improvement Suggestions", styles["Heading2"])
    )

    if suggestions:
        suggestion_items = [
            ListItem(Paragraph(escape(item), styles["Normal"]))
            for item in suggestions
        ]

        content.append(
            ListFlowable(suggestion_items, bulletType="bullet")
        )
    else:
        content.append(
            Paragraph("No suggestions available.", styles["Normal"])
        )

    # Footer note
    content.append(Spacer(1, 25))

    content.append(
        Paragraph(
            "Generated by AI Resume Analyzer",
            styles["Italic"]
        )
    )

    # Build PDF
    pdf.build(content)

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Resume_Analysis_Report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
