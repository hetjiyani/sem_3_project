import os
import time
import base64
import json
import subprocess
import requests

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from ats_prompt import ATS_PROMPT


app = FastAPI()

templates = Jinja2Templates(directory="templates")

MODEL = "qwen3.5:4b"

OLLAMA_URL = "http://localhost:11434"

ALLOWED_TYPES = [
    "image/jpeg",
    "image/png"
]


# -----------------------------
# START OLLAMA
# -----------------------------

def start_ollama():

    try:

        requests.get(OLLAMA_URL, timeout=2)

        print("Ollama is already running.")

    except requests.exceptions.RequestException:

        print("Starting Ollama...")

        flags = (
            subprocess.CREATE_NO_WINDOW
            if os.name == "nt" else 0
        )

        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags
        )

        for _ in range(30):

            try:

                requests.get(OLLAMA_URL, timeout=2)

                print("Ollama started successfully.")

                return

            except requests.exceptions.RequestException:

                time.sleep(1)

        raise RuntimeError("Ollama could not start.")


# -----------------------------
# CHECK MODEL
# -----------------------------

def check_model():

    response = requests.post(
        f"{OLLAMA_URL}/api/show",
        json={"name": MODEL},
        timeout=30
    )

    response.raise_for_status()

    print("Qwen model found.")


# -----------------------------
# STARTUP
# -----------------------------

@app.on_event("startup")
def startup():

    start_ollama()

    check_model()

    print("ATS prompt loaded.")

    print("ATS system ready!")


# -----------------------------
# IMAGE ANALYSIS
# -----------------------------

def analyze_resume(image_bytes, image_type):

    encoded_image = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    response = requests.post(

        f"{OLLAMA_URL}/api/chat",

        json={

            "model": MODEL,

            "stream": False,

            "format": "json",

            "messages": [

                {
                    "role": "system",
                    "content": ATS_PROMPT
                },

                {
                    "role": "user",

                    "content": (
                        "Analyze this resume image "
                        "and evaluate it using the ATS rules."
                    ),

                    "images": [encoded_image]

                }

            ],

            "think": False,

                "options": {
                "temperature": 0.1,
                "num_predict": 1000
                }

        },

        timeout=600

    )

    response.raise_for_status()

    result = response.json()

    return json.loads(
        result["message"]["content"]
    )


# -----------------------------
# HOMEPAGE
# -----------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# -----------------------------
# UPLOAD IMAGE
# -----------------------------

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:

        return {
            "error": "Please upload a JPG, JPEG or PNG image."
        }

    image_bytes = await file.read()

    if not image_bytes:

        return {
            "error": "Uploaded image is empty."
        }

    if len(image_bytes) > 10 * 1024 * 1024:

        return {
            "error": "Image must be smaller than 10 MB."
        }

    try:

        print("Sending resume image to Qwen...")

        result = analyze_resume(
            image_bytes,
            file.content_type
        )

        print("Analysis completed.")

        return result

    except requests.exceptions.ConnectionError:

        return {
            "error": "Cannot connect to Ollama."
        }

    except requests.exceptions.Timeout:

        return {
            "error": "Qwen took too long to respond."
        }

    except json.JSONDecodeError:

        return {
            "error": "Model returned invalid JSON."
        }

    except Exception as e:

        print("ERROR:", str(e))

        return {
            "error": str(e)
        }
