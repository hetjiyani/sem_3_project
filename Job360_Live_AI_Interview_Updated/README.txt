JOB 360 - LIVE AI INTERVIEW

FILES
- main.py
- templates/index.html
- static/script.js
- static/style.css
- requirements.txt

SETUP (Windows / VS Code)

1. Open the project folder in VS Code.
2. Open Terminal and install packages:
   pip install -r requirements.txt

3. Make sure Ollama is installed.
4. Download the model once:
   ollama pull qwen3.5:4b

5. Check the resume JSON folder in main.py:
   RESUME_FOLDER = r"C:\Users\HET JIYANI\OneDrive\Desktop\sem_3_project\resume\extracted_data"

   Put the extracted resume JSON file in that folder. The app reads the newest .json file.

6. Run the server from the folder containing main.py:
   uvicorn main:app --reload

7. Open:
   http://127.0.0.1:8000

NOTES
- The original interview page layout and CSS design have been retained.
- Camera access works on localhost or HTTPS and requires browser permission.
- Speech recognition depends on browser support. Chrome is recommended.
- If microphone speech recognition is unavailable, type answers in the answer box.
- The AI generates three questions from the resume JSON and gives a final review.
- Browser speechSynthesis reads questions and the final feedback aloud.
- Ollama runs locally; the first response may take time.
- If Ollama does not start automatically, open another terminal and run:
  ollama serve
