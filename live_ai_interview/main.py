
import os
import json
import time
import uuid
import shutil
import subprocess
import requests

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from fastapi import Body
from fastapi.responses import HTMLResponse


# ---------------- BASIC SETTINGS ----------------

app = FastAPI()

MODEL = "qwen3.5:4b"
OLLAMA_URL = "http://localhost:11434"

BASE_DIR = Path(__file__).resolve().parent

RESUME_FOLDER = Path(
    r"C:\Users\HET JIYANI\OneDrive\Desktop\sem_3_project\resume\extracted_data"
)

DATA_FOLDER = BASE_DIR / "interview_data"
DATA_FOLDER.mkdir(exist_ok=True)

templates = Jinja2Templates(directory="templates")

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

TOTAL_QUESTIONS = 3

# Temporary interview storage
interviews = {}


# ---------------- START OLLAMA ----------------

def start_ollama():

    try:
        requests.get(OLLAMA_URL, timeout=2)
        print("Ollama is already running.")

    except requests.exceptions.RequestException:

        print("Starting Ollama...")

        ollama = shutil.which("ollama")

        if not ollama:
            raise RuntimeError("Ollama is not installed.")

        options = {}

        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NO_WINDOW

        subprocess.Popen(
            [ollama, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            **options
        )

        for i in range(30):

            try:
                requests.get(OLLAMA_URL, timeout=2)
                print("Ollama started.")
                break

            except requests.exceptions.RequestException:
                time.sleep(1)

        else:
            raise RuntimeError("Ollama failed to start.")


# ---------------- CHECK MODEL ----------------

def check_model():

    response = requests.get(
        f"{OLLAMA_URL}/api/tags",
        timeout=15
    )

    response.raise_for_status()

    models = response.json().get("models", [])

    available = any(
        model["name"].split(":")[0] == MODEL.split(":")[0]
        and model["name"] == MODEL
        for model in models
    )

    if not available:

        print("Downloading Qwen model...")

        subprocess.run(
            ["ollama", "pull", MODEL],
            check=True
        )

    print("Qwen model is ready.")


@app.on_event("startup")
def startup():

    start_ollama()
    check_model()

    print("AI Interview System Ready!")


# ---------------- SEND PROMPT TO QWEN ----------------

def ask_qwen(prompt, temperature=0.7, tokens=300):

    response = requests.post(

        f"{OLLAMA_URL}/api/generate",

        json={

            "model": MODEL,

            "prompt": prompt,

            "stream": False,

            "think": False,

            "options": {
                "temperature": temperature,
                "num_predict": tokens
            }
        },

        timeout=600
    )

    response.raise_for_status()

    return response.json()["response"].strip()


# ---------------- READ RESUME ----------------

def read_resume():

    if not RESUME_FOLDER.exists():
        raise FileNotFoundError(
            f"Resume folder not found: {RESUME_FOLDER}"
        )

    files = list(RESUME_FOLDER.glob("*.json"))

    if not files:
        raise FileNotFoundError(
            "No resume JSON file found."
        )

    # Select latest resume
    latest_file = max(
        files,
        key=lambda file: file.stat().st_mtime
    )

    with open(latest_file, "r", encoding="utf-8") as file:
        resume = json.load(file)

    return latest_file.name, json.dumps(
        resume,
        ensure_ascii=False
    )


# ---------------- GENERATE RANDOM QUESTION ----------------

def generate_question(resume, previous_questions):

    old_questions = "\n".join(previous_questions)

    prompt = f"""
You are a friendly technical interviewer.

Generate ONE new interview question using the candidate's resume.

RULES:

1. Generate the question yourself using Qwen.
2. Randomly select a topic from the resume.
3. Do not use predefined questions.
4. Use simple English.
5. Keep the question short and clear.
6. Ask only one thing.
7. Make it suitable for a fresher.
8. Do not repeat previous questions.
9. Choose a different topic whenever possible.
10. Return only the question.
11. Do not provide the answer or explanation.

CANDIDATE RESUME:

{resume}

PREVIOUS QUESTIONS:

{old_questions}

Generate one new random question now.
"""

    question = ask_qwen(
        prompt,
        temperature=0.9,
        tokens=100
    )

    question = question.strip().strip('"')

    if not question:
        raise ValueError("Qwen did not generate a question.")

    return question


# ---------------- GENERATE FINAL FEEDBACK ----------------

def generate_feedback(resume, answers):

    interview_text = ""

    for i, item in enumerate(answers):

        interview_text += f"""
Question {i + 1}: {item['question']}

Candidate Answer: {item['answer']}
"""

    prompt = f"""
You are an experienced technical interviewer.

Evaluate this candidate fairly for an ENTRY-LEVEL / FRESHER position.

IMPORTANT SCORING RULES:

1. Be encouraging and fair to freshers.
2. Do not expect professional-level knowledge.
3. Give marks for partially correct answers.
4. Do not give low marks just because an answer is short.
5. Focus on technical understanding, not answer length.
6. Accept simple English explanations.
7. Do not penalize grammar mistakes unless communication
   becomes difficult to understand.
8. Consider the difficulty of each question.
9. Give marks based on actual answer quality.
10. Do not automatically give high or low scores.
11. Reward correct concepts even if the explanation
    is not perfect.
12. Evaluate all three answers together.

SCORING SYSTEM (100 MARKS):

Technical Knowledge: 35 marks
Answer Correctness: 25 marks
Problem Solving: 15 marks
Communication: 10 marks
Resume Alignment: 10 marks
Confidence and Clarity: 5 marks

SCORING GUIDELINES:

90-100: Excellent
80-89: Very Good
70-79: Good
60-69: Average
50-59: Needs Improvement
Below 50: Weak Understanding

IMPORTANT:
A fresher who understands the basic concepts and
explains them correctly should receive a good score.

Calculate the score using the above weights.
Do not randomly assign marks.

Return ONLY valid JSON:

{{
    "overall_score": 0,

    "score_breakdown": {{
        "technical_knowledge": 0,
        "answer_correctness": 0,
        "problem_solving": 0,
        "communication": 0,
        "resume_alignment": 0,
        "confidence_clarity": 0
    }},

    "communication": "Feedback",
    "technical_knowledge": "Feedback",
    "resume_alignment": "Feedback",

    "strengths": [
        "Strength 1",
        "Strength 2"
    ],

    "improvements": [
        "Improvement 1",
        "Improvement 2"
    ],

    "final_suggestion": "Suggestion"
}}

The overall score MUST equal the sum of all
six score_breakdown values.

RESUME:
{resume}

INTERVIEW ANSWERS:
{interview_text}

Now evaluate fairly and return JSON only.
"""

    result = ask_qwen(
        prompt,
        temperature=0.1,
        tokens=700
    )

    start = result.find("{")
    end = result.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("Qwen returned invalid feedback.")

    feedback = json.loads(result[start:end + 1])

    return feedback


# ---------------- SAVE INTERVIEW ----------------

def save_interview(session_id):

    interview = interviews[session_id]

    data = {
        "resume": interview["resume_file"],
        "answers": interview["answers"],
        "feedback": interview.get("feedback")
    }

    file_path = DATA_FOLDER / f"{session_id}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# ---------------- HOME PAGE ----------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ---------------- START INTERVIEW ----------------

@app.post("/start-interview")
def start_interview():

    try:

        resume_file, resume = read_resume()

        session_id = str(uuid.uuid4())

        interviews[session_id] = {

            "resume": resume,

            "resume_file": resume_file,

            "answers": [],

            "questions": [],

            "feedback": None
        }

        # Qwen generates the first question
        question = generate_question(
            resume,
            []
        )

        interviews[session_id]["questions"].append(question)

        save_interview(session_id)

        return {

            "session_id": session_id,

            "question": question,

            "question_number": 1,

            "total_questions": TOTAL_QUESTIONS

        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ---------------- SUBMIT ANSWER ----------------

@app.post("/submit-answer")
def submit_answer(data: dict = Body(...)):

    session_id = data.get("session_id")
    answer = data.get("answer", "").strip()

    if session_id not in interviews:
        raise HTTPException(404, "Interview not found.")

    if not answer:
        raise HTTPException(400, "Please provide an answer.")

    interview = interviews[session_id]

    if len(interview["answers"]) >= TOTAL_QUESTIONS:
        raise HTTPException(400, "Interview already completed.")

    # Save candidate answer
    current_question = interview["questions"][-1]

    interview["answers"].append({

        "question": current_question,

        "answer": answer

    })

    answered = len(interview["answers"])

    # After three answers, generate feedback
    if answered == TOTAL_QUESTIONS:

        feedback = generate_feedback(
            interview["resume"],
            interview["answers"]
        )

        interview["feedback"] = feedback

        save_interview(session_id)

        return {

            "completed": True,

            "feedback": feedback

        }

    # Generate next question using Qwen
    question = generate_question(

        interview["resume"],

        interview["questions"]

    )

    interview["questions"].append(question)

    save_interview(session_id)

    return {

        "completed": False,

        "question": question,

        "question_number": answered + 1,

        "total_questions": TOTAL_QUESTIONS

    }


# ---------------- HEALTH CHECK ----------------

@app.get("/health")
def health():

    return {
        "status": "running",
        "model": MODEL
    }


# ---------------- RUN SERVER ----------------

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8001
    )
