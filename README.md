# Nexus AI - Resume Screener & Perfect Resume Builder 🚀

Nexus AI is an intelligent, AI-powered application designed to streamline the recruitment process. It allows recruiters to dynamically generate Job Descriptions and gives candidates the ability to upload their resumes, receive an ATS (Applicant Tracking System) match score, get a deep AI analysis, and even rebuild their resume into a perfectly optimized, downloadable PDF.

## 🌟 Features

* **AI-Powered Job Descriptions:** Automatically generate professional job descriptions using the Llama 3.1 model based on the company name and role.
* **ATS Match Scoring:** Uses NLP (TF-IDF & Cosine Similarity) to compare candidate resumes against the generated job description and output an accurate ATS score.
* **AI Deep Analysis:** Provides a detailed markdown evaluation of the uploaded resume, highlighting quick fixes and suggesting top rebuilt bullet points with metrics.
* **One-Click Perfect Resume Builder:** Rewrites the candidate's resume to perfectly match the job description using advanced AI JSON formatting.
* **Export to PDF:** Instantly generate and download the rebuilt, visually appealing resume as a PDF using `html2pdf.js`.
* **Authentication System:** Integrated SQLite database for both recruiter and candidate signups/logins.

## 🛠️ Tech Stack

* **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript, Marked.js, html2pdf.js
* **Backend:** FastAPI, Python, SQLAlchemy, SQLite
* **AI & NLP:** [Ollama](https://ollama.com/) (Llama 3.1 Model), scikit-learn (TF-IDF), PyPDF2

## 📁 Project Structure

```text
nexus-ai-resume-screener/
│
├── frontend/
│   ├── dashboard.html     # Recruiter configuration & JD generation interface
│   └── index.html         # Main Candidate upload, analysis & resume builder UI
│
├── backend/
│   ├── main.py            # FastAPI application & AI endpoints
│   ├── recruiter.db       # SQLite database (generated automatically)
│   └── requirements.txt   # Python dependencies
│
└── README.md
⚙️ Prerequisites
Before running the application, ensure you have the following installed:

Python 3.8+

Ollama: Download and install from ollama.com.

🚀 Installation & Setup
1. Clone the repository
    git clone <your-github-repo-url>cd nexus-ai-resume-screener/backend

2. Install Python Dependencies
Install the required packages using the provided requirements.txt:

    pip install -r requirements.txt

3. Setup the AI Model
Ensure Ollama is running in the background, then pull the required model:

    ollama pull llama3.1
4. Start the Backend Server
Run the FastAPI server using Uvicorn:

    uvicorn main:app --reload

    Gemini said
Here is the complete README.md file based on your codebase. You can copy the content inside the block below and paste it directly into your file.

Markdown
# Nexus AI - Resume Screener & Perfect Resume Builder 🚀

Nexus AI is an intelligent, AI-powered recruitment platform designed to bridge the gap between hiring managers and candidates. It allows recruiters to dynamically generate tailored Job Descriptions (JDs) using Llama 3.1 and gives candidates the ability to upload their resumes for deep AI analysis, ATS scoring, and automated resume rebuilding.

## 🌟 Features

* **Recruiter & Candidate Portals:** Secure authentication system using SQLite for both recruiters (to configure roles) and candidates (to evaluate resumes).
* **AI-Powered Job Descriptions:** Automatically generate professional, highly specific job descriptions using Llama 3.1 based on company name and target role.
* **Smart ATS Match Scoring:** Uses Natural Language Processing (TF-IDF & Cosine Similarity) combined with rule-based heuristics to compare uploaded resumes against the generated JD.
* **AI Deep Analysis:** Scans resumes to highlight missing skills ("Quick Fixes") and suggests top rebuilt bullet points optimized with impact metrics.
* **One-Click Perfect Resume Builder:** Leverages LLM JSON-formatting to intelligently rewrite and map the candidate's existing experience into a highly optimized, ATS-friendly resume template.
* **Instant PDF Export:** Seamlessly generate and download the rebuilt, visually appealing resume as a PDF.

## 🛠️ Tech Stack

**Frontend:**
* HTML5 & Tailwind CSS
* Vanilla JavaScript
* Marked.js (for Markdown rendering)
* html2pdf.js (for PDF generation)

**Backend & AI:**
* Python 3.11
* FastAPI & Uvicorn (REST API)
* SQLite & SQLAlchemy (Database & ORM)
* [Ollama](https://ollama.com/) (Local AI inference using Llama 3.1)
* Scikit-Learn (TF-IDF Vectorization)
* PyPDF2 (PDF text extraction)

## 📁 Project Structure

```text
nexus-ai-resume-screener/
│
├── frontend/
│   ├── dashboard.html     # Recruiter configuration & JD generation interface
│   └── index.html         # Main Candidate upload, analysis & resume builder UI
│
├── backend/
│   ├── main.py            # FastAPI application & AI endpoints
│   ├── recruiter.db       # SQLite database (generated automatically)
│   └── requirements.txt   # Python dependencies
│
└── README.md
⚙️ Prerequisites
Before running the application, ensure you have the following installed:

Python 3.8+

Ollama: Download and install from ollama.com.

🚀 Installation & Setup
1. Clone the repository

Bash
git clone <your-github-repo-url>
cd nexus-ai-resume-screener/backend
2. Install Python Dependencies
Install the required packages using the provided requirements.txt:

Bash
pip install -r requirements.txt
3. Setup the AI Model
Ensure Ollama is running in the background, then pull the required model:

Bash
ollama pull llama3.1
4. Start the Backend Server
Run the FastAPI server using Uvicorn:

Bash
uvicorn main:app --reload
💡 Usage Guide
For Recruiters:

Navigate to the recruiter dashboard (frontend/dashboard.html).

Create an account or log in.

Enter your company name and the role you are hiring for.

Click "Generate Description with Llama 3.1" to create a target JD.

Save the configuration and proceed to the screening interface.

For Candidates:

Access the main platform (frontend/index.html).

Create a candidate account.

Upload your current resume (PDF format).

Review your ATS Match Score and the AI Deep Analysis.

Click "Build Perfect Resume" to let the AI rewrite and format your resume.

Click "Download PDF" to export your new, ATS-optimized resume.

🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page if you want to contribute.