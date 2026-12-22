AI TECHNICAL INTERVIEW

Folder structure:
live_ai_interview/
  main.py
  interview_data/
  static/
    script.js
    style.css
  templates/
    index.html
  requirements.txt

1. Ensure Ollama is installed and the `ollama` command works in PowerShell.
2. The app uses the latest JSON file from:
   C:\Users\HET JIYANI\OneDrive\Desktop\sem_3_project\resume\extracted_data
   If your resume JSON folder differs, edit RESUME_DATA_DIR at the top of main.py.
3. Open terminal in the live_ai_interview folder.
4. Activate your existing environment:
   ..\env\Scripts\Activate.ps1
5. Install packages:
   pip install -r requirements.txt
6. Run:
   python main.py
7. Open in Chrome:
   http://127.0.0.1:8001

Ollama is started automatically. If qwen3.5:4b is missing, it is pulled automatically.
First startup may take time while the model is downloaded and loaded.

The AI speaks questions using the browser's built-in SpeechSynthesis voice.
Speech-to-text uses Chrome's Web Speech Recognition API.
To submit an answer, click Stop Speaking and press Ctrl+Enter in the answer area.
You may also type an answer and press Ctrl+Enter.

API:
GET  /
GET  /health
POST /start-interview
POST /submit-answer
POST /end-interview
