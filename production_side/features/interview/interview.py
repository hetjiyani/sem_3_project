import json
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path

import requests
from fastapi import APIRouter, Body, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from auth.session import is_authenticated, require_auth_api

router = APIRouter(tags=["interview"])

# ==========================================
# BASIC SETTINGS
# ==========================================

MODEL = "qwen3.5:4b"
OLLAMA_URL = "http://localhost:11434"
TOTAL_QUESTIONS = 3

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

RESUME_FOLDER = Path(
    r"C:\Users\HET JIYANI\OneDrive\Desktop\sem_3_project\resume\extracted_data"
)
FALLBACK_RESUME_FOLDERS = [
    BASE_DIR / "resume_data",
    ROOT_DIR / "features" / "profile" / "uploads" / "resumes",
]

DATA_FOLDER = BASE_DIR / "interview_data"
DATA_FOLDER.mkdir(exist_ok=True)

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])

interviews = {}


# ==========================================
# START OLLAMA
# ==========================================

def start_ollama():
    try:
        requests.get(OLLAMA_URL, timeout=2)
        print("Ollama is already running.")
        return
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
        **options,
    )

    for _ in range(30):
        try:
            requests.get(OLLAMA_URL, timeout=2)
            print("Ollama started.")
            return
        except requests.exceptions.RequestException:
            time.sleep(1)

    raise RuntimeError("Ollama failed to start.")


# ==========================================
# CHECK MODEL
# ==========================================

def check_model():
    response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=15)
    response.raise_for_status()

    models = response.json().get("models", [])
    available = any(model.get("name") == MODEL for model in models)

    if not available:
        print(f"Downloading {MODEL} model...")
        ollama = shutil.which("ollama") or "ollama"
        subprocess.run([ollama, "pull", MODEL], check=True)

    print("Qwen model is ready.")


def ensure_ollama_ready():
    start_ollama()
    check_model()


# ==========================================
# SEND PROMPT TO QWEN
# ==========================================

def ask_qwen(prompt, temperature=0.7, tokens=300, json_mode=False):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "temperature": temperature,
            "num_predict": tokens,
        },
    }

    if json_mode:
        payload["format"] = "json"

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json=payload,
        timeout=600,
    )
    response.raise_for_status()

    result = response.json()
    return result.get("response", "").strip()


# ==========================================
# EXTRACT JSON
# ==========================================

def extract_json(result):
    result = result.strip()
    result = result.replace("```json", "")
    result = result.replace("```", "")

    start = result.find("{")
    end = result.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("Qwen returned invalid JSON.")

    return json.loads(result[start : end + 1])


# ==========================================
# READ RESUME
# ==========================================

def read_resume():
    search_folders = [RESUME_FOLDER, *FALLBACK_RESUME_FOLDERS]

    for folder in search_folders:
        if folder.exists():
            files = list(folder.glob("*.json"))
            if files:
                latest_file = max(files, key=lambda file: file.stat().st_mtime)
                with open(latest_file, "r", encoding="utf-8") as file:
                    resume = json.load(file)
                return latest_file.name, json.dumps(resume, ensure_ascii=False)

    if not RESUME_FOLDER.exists():
        raise FileNotFoundError(f"Resume folder not found: {RESUME_FOLDER}")

    raise FileNotFoundError("No resume JSON file found.")


# ==========================================
# GENERATE CASUAL TALK + QUESTION
# ==========================================

def generate_interview_turn(resume, previous_questions, question_number):
    previous = "\n".join(previous_questions)

    if question_number == 1:
        conversation_instruction = """
Start with a friendly and natural welcome.

For example, greet the candidate, help them feel comfortable,
and tell them that this will be a short conversation.

Do not ask the technical question in the casual_talk.
"""
    else:
        conversation_instruction = """
Start with a natural conversational transition.

Acknowledge that the candidate has just answered.
You can say something like:
"That's interesting, thanks for sharing that."

Then smoothly introduce the next topic.

Do not repeat the previous question.
Do not ask the technical question in casual_talk.
"""

    prompt = f"""
You are a friendly human technical interviewer.

You are interviewing a fresher based on their resume.

Your job is to sound natural, friendly and conversational.

QUESTION NUMBER: {question_number}

{conversation_instruction}

Generate:

1. casual_talk:
A short natural sentence or two.
It will be spoken by the AI but will NOT be displayed on screen.

2. question:
One new technical interview question based on the resume.
It will be displayed on screen after casual_talk finishes.

RULES:

- Use simple English.
- Sound like a real human interviewer.
- Be friendly, not robotic.
- Ask only one technical question.
- Keep the technical question short.
- Do not generate an answer.
- Do not repeat previous questions.
- Choose a different resume topic whenever possible.
- Make the question suitable for a fresher.
- Keep casual_talk around 10-25 words.
- Never put the actual technical question inside casual_talk.

PREVIOUS QUESTIONS:

{previous}

RESUME:

{resume}

Return only JSON in this format:

{{
    "casual_talk": "A friendly conversational sentence.",
    "question": "Your technical interview question?"
}}
"""

    result = ask_qwen(
        prompt,
        temperature=0.8,
        tokens=250,
        json_mode=True,
    )

    data = extract_json(result)

    casual_talk = str(data.get("casual_talk", "")).strip()
    question = str(data.get("question", "")).strip()

    if not casual_talk or not question:
        raise ValueError("Qwen did not generate the conversation and question.")

    return {
        "casual_talk": casual_talk,
        "question": question,
    }


# ==========================================
# GENERATE FINAL FEEDBACK
# ==========================================

def generate_feedback(resume, answers):
    interview_text = ""

    for i, item in enumerate(answers):
        interview_text += f"""
Question {i + 1}: {item['question']}

Candidate Answer: {item['answer']}
"""

    prompt = f"""
You are an experienced and friendly human technical interviewer.

Evaluate this candidate fairly for an ENTRY-LEVEL / FRESHER position.

Evaluate all three answers together.

SCORING SYSTEM: 100 MARKS

Technical Knowledge: 35
Answer Correctness: 25
Problem Solving: 15
Communication: 10
Resume Alignment: 10
Confidence and Clarity: 5

RULES:

1. Be fair to freshers.
2. Give marks for partially correct answers.
3. Accept simple English explanations.
4. Do not penalize minor grammar mistakes.
5. Focus on technical understanding.
6. Do not randomly assign marks.
7. Reward correct concepts.
8. Consider the difficulty of each question.
9. Evaluate all three answers together.

SPOKEN FEEDBACK:

Generate natural spoken feedback of approximately 80-120 words.

It should take approximately 30 seconds to 1 minute to speak.

The spoken feedback should:

- Thank the candidate for completing the interview.
- Mention their overall performance.
- Mention one or two strengths.
- Explain the most important improvement area.
- Give practical advice.
- End with an encouraging sentence.

Sound like a real interviewer talking to a candidate.

Do not read every individual score aloud.
Do not use bullet points in spoken_feedback.

Return ONLY valid JSON:

{{
    "overall_score": 75,

    "score_breakdown": {{
        "technical_knowledge": 25,
        "answer_correctness": 20,
        "problem_solving": 11,
        "communication": 8,
        "resume_alignment": 7,
        "confidence_clarity": 4
    }},

    "communication": "Detailed communication feedback.",

    "technical_knowledge": "Detailed technical feedback.",

    "resume_alignment": "Detailed resume alignment feedback.",

    "strengths": [
        "Strength 1",
        "Strength 2"
    ],

    "improvements": [
        "Improvement 1",
        "Improvement 2"
    ],

    "final_suggestion": "Practical suggestion for the candidate.",

    "spoken_feedback": "Your natural spoken feedback of 80-120 words."
}}

The overall score must equal the sum of the six breakdown values.

RESUME:

{resume}

INTERVIEW ANSWERS:

{interview_text}

Now evaluate the candidate and return valid JSON only.
"""

    result = ask_qwen(
        prompt,
        temperature=0.1,
        tokens=1100,
        json_mode=True,
    )

    feedback = extract_json(result)

    required_fields = [
        "score_breakdown",
        "communication",
        "technical_knowledge",
        "resume_alignment",
        "strengths",
        "improvements",
        "final_suggestion",
        "spoken_feedback",
    ]

    for field in required_fields:
        if field not in feedback:
            raise ValueError(f"Feedback missing: {field}")

    breakdown = feedback["score_breakdown"]

    score_fields = [
        "technical_knowledge",
        "answer_correctness",
        "problem_solving",
        "communication",
        "resume_alignment",
        "confidence_clarity",
    ]

    for field in score_fields:
        if field not in breakdown:
            raise ValueError(f"Score breakdown missing: {field}")

    total = sum(int(breakdown[field]) for field in score_fields)
    feedback["overall_score"] = total

    return feedback


# ==========================================
# SAVE INTERVIEW
# ==========================================

def save_interview(session_id):
    interview = interviews[session_id]

    data = {
        "resume": interview["resume_file"],
        "answers": interview["answers"],
        "feedback": interview.get("feedback"),
    }

    file_path = DATA_FOLDER / f"{session_id}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# ==========================================
# INTERVIEW ROOM PAGE (FULL-SCREEN, NO MENU)
# ==========================================

@router.get("/interview", response_class=HTMLResponse)
async def interview_page(request: Request):
    authed = is_authenticated(request)
    return templates.TemplateResponse(
        request=request,
        name="interview.html",
        context={"auth_required": not authed},
    )


# ==========================================
# START INTERVIEW
# ==========================================

@router.post("/start-interview")
def start_interview(request: Request):
    require_auth_api(request)
    try:
        ensure_ollama_ready()
        resume_file, resume = read_resume()

        session_id = str(uuid.uuid4())

        interviews[session_id] = {
            "resume": resume,
            "resume_file": resume_file,
            "answers": [],
            "questions": [],
            "feedback": None,
        }

        turn = generate_interview_turn(resume, [], 1)

        interviews[session_id]["questions"].append(turn["question"])
        save_interview(session_id)

        return {
            "session_id": session_id,
            "resume_file": resume_file,
            "casual_talk": turn["casual_talk"],
            "question": turn["question"],
            "question_number": 1,
            "total_questions": TOTAL_QUESTIONS,
        }

    except Exception as error:
        print("START INTERVIEW ERROR:", error)
        raise HTTPException(status_code=500, detail=str(error))


# ==========================================
# SUBMIT ANSWER
# ==========================================

@router.post("/submit-answer")
def submit_answer(request: Request, data: dict = Body(...)):
    require_auth_api(request)
    session_id = data.get("session_id")
    answer = data.get("answer", "").strip()

    if session_id not in interviews:
        raise HTTPException(status_code=404, detail="Interview not found.")

    if not answer:
        raise HTTPException(status_code=400, detail="Please provide an answer.")

    interview = interviews[session_id]

    if len(interview["answers"]) >= TOTAL_QUESTIONS:
        raise HTTPException(status_code=400, detail="Interview already completed.")

    current_question = interview["questions"][-1]

    interview["answers"].append({
        "question": current_question,
        "answer": answer,
    })

    answered = len(interview["answers"])

    try:
        if answered == TOTAL_QUESTIONS:
            feedback = generate_feedback(
                interview["resume"],
                interview["answers"],
            )
            interview["feedback"] = feedback
            save_interview(session_id)

            return {
                "completed": True,
                "closing_talk": (
                    "Thank you for answering all three questions. "
                    "It was nice talking with you. "
                    "Let me share how you performed in this interview."
                ),
                "feedback": feedback,
            }

        turn = generate_interview_turn(
            interview["resume"],
            interview["questions"],
            answered + 1,
        )

        interview["questions"].append(turn["question"])
        save_interview(session_id)

        return {
            "completed": False,
            "casual_talk": turn["casual_talk"],
            "question": turn["question"],
            "question_number": answered + 1,
            "total_questions": TOTAL_QUESTIONS,
        }

    except Exception as error:
        # Roll back the appended answer so the candidate can retry submission
        interview["answers"].pop()
        print("SUBMIT ANSWER ERROR:", error)
        raise HTTPException(status_code=500, detail=str(error))


# ==========================================
# INTERVIEW STATUS / HEALTH
# ==========================================

@router.get("/interview/health")
def interview_health(request: Request):
    require_auth_api(request)
    ollama_running = False
    try:
        requests.get(OLLAMA_URL, timeout=1.5)
        ollama_running = True
    except requests.exceptions.RequestException:
        pass

    return {
        "status": "running",
        "model": MODEL,
        "ollama_running": ollama_running,
    }
