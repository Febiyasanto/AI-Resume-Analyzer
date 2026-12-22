# AI Resume Analyzer

An intelligent resume analysis web application built with Python and Flask. It extracts information from resumes, compares candidate skills with job requirements, identifies missing skills, and generates a downloadable PDF analysis report.


## Application Screenshots

### Homepage
![AI Resume Analyzer Homepage](screenshots/homepage.png)

### Resume Analysis Results
![Resume Analysis Results](screenshots/analysis-results.png)

### Skills Analysis
![Skills Analysis](screenshots/skills-analysis.png)


## Features

- Upload resumes in PDF and DOCX formats.
- Extract text from uploaded resumes.
- Identify recognized technical and soft skills.
- Compare resumes with job descriptions.
- Calculate text similarity using TF-IDF and cosine similarity.
- Identify matching and missing skills.
- Evaluate resume strength based on recognized required skills.
- Generate resume improvement suggestions.
- Download a PDF analysis report.

## Technologies Used

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript
- **NLP and Machine Learning:** Scikit-learn, TF-IDF, Cosine Similarity
- **Document Processing:** PyPDF2, python-docx
- **PDF Generation:** ReportLab

## Project Structure

```text
AI_Resume_Analyzer/
│
├── app.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── index.html
│   └── result.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── uploads/
└── venv/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Resume_Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Git Bash on Windows:

```bash
source venv/Scripts/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open the following URL in your browser:

```text
http://127.0.0.1:5000
```

## How It Works

1. Upload a resume in PDF or DOCX format.
2. Enter the job description.
3. The application extracts text from the resume.
4. Recognized skills are identified from both the resume and job description.
5. TF-IDF and cosine similarity calculate textual similarity.
6. Matching and missing skills are displayed.
7. Resume strength and improvement suggestions are generated.
8. Download the analysis report as a PDF.

## Scoring Method

The application uses two separate measurements:

- **Text Similarity Score:** Measures textual similarity between the resume and job description using TF-IDF and cosine similarity.
- **Resume Strength:** Calculates the percentage of recognized required skills present in the resume.

These scores are indicators for resume analysis, not predictions of hiring success.

## Future Enhancements

- Expand the skill database.
- Add support for more resume formats.
- Improve skill extraction using advanced NLP techniques.
- Add resume section detection.
- Introduce user accounts and analysis history.
- Improve report formatting and visualizations.

## Author

Developed as an original portfolio project to demonstrate Python, Flask, document processing, and machine learning fundamentals.
