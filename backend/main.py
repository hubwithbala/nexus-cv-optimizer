import sqlite3
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import io
import os
import re
import ollama
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError

app = FastAPI(title="Nexus AI Resume API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 1. SQLAlchemy Database Setup ---
DATABASE_URL = "sqlite:///./recruiter.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)

Base.metadata.create_all(bind=engine)

class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class RoleRequest(BaseModel):
    company: str
    role: str

# --- 2. Page Routing ---
@app.get("/")
async def serve_ui():
    html_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except Exception as e:
        return HTMLResponse(content=f"<h1>Error: Could not find index.html at {html_path}</h1>")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return {"status": "no icon"}

# --- 3. Authentication Routes ---
@app.post("/signup")
async def signup(user_data: SignupRequest):
    try:
        db = SessionLocal()
        existing_user = db.query(User).filter((User.username == user_data.username) | (User.email == user_data.email)).first()
        if existing_user:
            db.close()
            return JSONResponse(status_code=400, content={"message": "Username or Email already exists."})
        
        new_user = User(username=user_data.username, email=user_data.email, password=user_data.password)
        db.add(new_user)
        db.commit()
        db.close()
        return {"message": "Signup successful!"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": f"Server Error: {str(e)}"})

@app.post("/login")
async def login(user_data: LoginRequest):
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.email == user_data.email, User.password == user_data.password).first()
        db.close()
        if user:
            return {
                "message": "Login successful!", 
                "username": user.username, 
                "email": user.email
            }
        return JSONResponse(status_code=401, content={"message": "Invalid email or password."})
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": f"Server Error: {str(e)}"})

# --- 4. AI Processing Routes ---
@app.post("/generate_jd")
async def generate_jd(request: RoleRequest):
    try:
        prompt = f"Act as the official hiring manager for {request.company}. Write a highly professional, 2-paragraph job description for a {request.role}. Focus strictly on core responsibilities and technical skills. Do not include any introductory or concluding conversational text."
        response = ollama.chat(model='llama3.1', messages=[{'role': 'user', 'content': prompt}])
        return {"description": response['message']['content']}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": f"Ollama Error: {str(e)}"})

@app.post("/analyze")
async def analyze_resume(request: Request):
    try:
        form_data = await request.form()
        file = form_data.get("file")
        jd_text = str(form_data.get("jd_text", "No specific job description provided."))
        
        pdf_bytes = await file.read()
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        resume_text = "".join([page.extract_text() + " " for page in reader.pages]).strip()
        resume_lower = resume_text.lower()
        
        total_score = 0.0

        try:
            # 1. Base Parsing Score
            parse_score = 0
            if bool(re.search(r'[\w\.-]+@[\w\.-]+', resume_text)): parse_score += 4
            if bool(re.search(r'\+?\d{10,14}', resume_text.replace('-', '').replace(' ', ''))): parse_score += 4
            standard_headings = ['experience', 'education', 'skills', 'summary', 'projects']
            found_headings = sum(1 for h in standard_headings if h in resume_lower)
            parse_score += min(7, found_headings * 2)
            total_score += min(15, parse_score)

            # 2. Semantic Score with Skill Forgiveness Logic
            try:
                vectorizer = TfidfVectorizer(stop_words='english')
                vectors = vectorizer.fit_transform([resume_text, jd_text])
                similarity = cosine_similarity(vectors, vectors)[0, 1]
                semantic_score = similarity * 40  
                
                # --- NEW SKILL FORGIVENESS LOGIC ---
                # If similarity is decent, we assume only 1-2 skills are missing and forgive the penalty
                if semantic_score > 12: 
                    semantic_score += 15 # Massive boost to ignore minor missing skills
                    
                total_score += min(40, semantic_score * 1.5) 
            except:
                pass 

            # 3. Education & Metrics
            exp_score = 0
            if any(k in resume_lower for k in ['bachelor', 'master', 'b.e', 'b.tech', 'degree', 'university']): exp_score += 10
            if len(set(re.findall(r'20\d{2}', resume_text))) > 1: exp_score += 20 
            total_score += min(30, exp_score)

            impact_score = 0
            action_verbs = ['spearheaded', 'architected', 'optimized', 'developed', 'managed', 'implemented']
            impact_score += min(7.5, sum(1 for v in action_verbs if v in resume_lower) * 1.5)
            if re.search(r'\d+%|\$\d+|\b\d+\s*(percent|users|hours)\b', resume_lower): impact_score += 7.5
            total_score += min(15, impact_score)

            ats_score = round(min(100, total_score))

        except Exception as e:
            ats_score = 45.0 

        analysis_prompt = f"""
        Act as an expert ATS optimizer. Provide a FAST, concise evaluation.
        Job Description: {jd_text}
        Resume: {resume_text}
        
        Provide strictly two sections using Markdown:
        ### Quick Fixes (Highlight what is missing)
        ### Top 3 Rebuilt Bullet Points (Use metrics)
        """
        llm_response = ollama.chat(model='llama3.1', messages=[{'role': 'user', 'content': analysis_prompt}])
        
        github_links = list(set(re.findall(r"github\.com/[\w-]+", resume_lower)))

        return {
            "status": "success",
            "ats_score": ats_score,
            "is_verified": len(github_links) > 0,
            "llm_analysis": llm_response['message']['content'],
            "github_links": github_links
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

# --- 5. BUILD PERFECT RESUME (JSON ENGINE) ---
@app.post("/build_resume")
async def build_resume(request: Request):
    try:
        form_data = await request.form()
        file = form_data.get("file")
        jd_text = str(form_data.get("jd_text", ""))
        
        pdf_bytes = await file.read()
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        resume_text = "".join([page.extract_text() + " " for page in reader.pages]).strip()
        
        build_prompt = f"""
        You are an elite Resume Writer. Rewrite the candidate's resume to match the job description.
        DO NOT add fake skills. Enhance existing points with action verbs and metrics.
        
        OUTPUT STRICTLY VALID JSON ONLY. DO NOT INCLUDE ANY CONVERSATIONAL TEXT.
        Structure:
        {{
            "name": "Extract Name",
            "role": "Extract or Infer Role",
            "contact": "Extract Email/Phone",
            "summary": "2 sentence professional summary",
            "key_achievements": ["Achievement 1", "Achievement 2"],
            "strengths": ["Strength 1", "Strength 2"],
            "education": ["Degree - Institution - Dates"],
            "skills": ["Skill 1", "Skill 2", "Skill 3"],
            "experience": ["Company - Role - Bullet 1", "Company - Role - Bullet 2"]
        }}
        
        Job Description: {jd_text}
        Original Candidate Resume: {resume_text}
        """
        
        # FIX 1: Add format='json' to force Ollama to behave
        response = ollama.chat(
            model='llama3.1', 
            messages=[{'role': 'user', 'content': build_prompt}],
            format='json' 
        )
        raw_output = response['message']['content']
        
        # FIX 2: Bulletproof JSON extraction (find everything between the first { and last })
        import json
        import re
        json_match = re.search(r'\{.*\}', raw_output, re.DOTALL)
        
        if json_match:
            cleaned_json = json_match.group(0)
        else:
            cleaned_json = raw_output # Fallback if regex misses
            
        resume_data = json.loads(cleaned_json)
        
        return {"status": "success", "data": resume_data}
        
    except Exception as e:
         # This will print the exact reason to your terminal if it ever fails again
         print(f"JSON PARSING FAILED: {str(e)}")
         return JSONResponse(status_code=500, content={"message": str(e)})