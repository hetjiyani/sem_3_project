
const startButton = document.getElementById("startButton");
const speakButton = document.getElementById("speakButton");
const stopButton = document.getElementById("stopButton");
const submitButton = document.getElementById("submitButton");
const endButton = document.getElementById("endButton");

const answer = document.getElementById("answer");
const question = document.getElementById("question");
const message = document.getElementById("message");

let sessionId = null;
let cameraStream = null;
let recognition = null;
let listening = false;
let currentQuestion = "";
let interviewActive = false;


// ---------------- AI SPEAKS QUESTION ----------------

function speakQuestion(text) {

    speechSynthesis.cancel();

    const voice = new SpeechSynthesisUtterance(text);

    voice.lang = "en-IN";
    voice.rate = 0.9;

    voice.onstart = () => {
        document.getElementById("aiStatus").textContent =
            "AI is speaking...";
    };

    voice.onend = () => {
        document.getElementById("aiStatus").textContent =
            "Waiting for your answer";
    };

    speechSynthesis.speak(voice);
}


document.getElementById("repeatButton").onclick = () => {

    if (currentQuestion) {
        speakQuestion(currentQuestion);
    }

};


document.getElementById("stopVoiceButton").onclick = () => {

    speechSynthesis.cancel();

};


// ---------------- SHOW QUESTION ----------------

function showQuestion(text, number) {

    currentQuestion = text;

    question.textContent = text;

    document.getElementById("questionBadge").textContent =
        `Question ${number} / 3`;

    document.getElementById("progress").textContent =
        number - 1;

    document.getElementById("progressFill").style.width =
        ((number - 1) / 3) * 100 + "%";

    for (let i = 1; i <= 3; i++) {

        document.getElementById("step" + i)
            .classList.toggle("active", i === number);

        document.getElementById("step" + i)
            .classList.toggle("done", i < number);

    }

    answer.value = "";

    document.getElementById("repeatButton").disabled = false;
    document.getElementById("stopVoiceButton").disabled = false;

    speakQuestion(text);

}


// ---------------- CAMERA ----------------

async function startCamera() {

    try {

        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: false
        });

        document.getElementById("camera").srcObject = cameraStream;

        document.getElementById("cameraPlaceholder").style.display =
            "none";

    } catch (error) {

        message.textContent =
            "Camera permission not available. You can continue without video.";

    }

}


function stopCamera() {

    if (cameraStream) {

        cameraStream.getTracks().forEach(track => track.stop());

        cameraStream = null;

    }

}


// ---------------- SPEECH RECOGNITION ----------------

function setupMicrophone() {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {

        speakButton.disabled = true;

        message.textContent =
            "Speech recognition is not supported. You can type your answers.";

        return;

    }

    recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onstart = () => {

        listening = true;

        document.getElementById("recordingStatus").textContent =
            "Listening...";

    };

    recognition.onresult = event => {

        let text = "";

        for (let i = 0; i < event.results.length; i++) {

            text += event.results[i][0].transcript + " ";

        }

        answer.value = text.trim();

    };

    recognition.onend = () => {

        listening = false;

        document.getElementById("recordingStatus").textContent =
            "Not recording";

        speakButton.disabled = !interviewActive;

        stopButton.disabled = true;

    };

    recognition.onerror = event => {

        message.textContent = "Microphone error: " + event.error;

    };

}


speakButton.onclick = () => {

    if (recognition && !listening) {

        recognition.start();

        speakButton.disabled = true;
        stopButton.disabled = false;

    }

};


stopButton.onclick = () => {

    if (recognition && listening) {

        recognition.stop();

    }

};


// ---------------- START INTERVIEW ----------------

startButton.onclick = async () => {

    startButton.disabled = true;

    message.textContent = "Qwen is reading your resume...";

    try {

        const response = await fetch("/start-interview", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail);
        }

        sessionId = data.session_id;

        interviewActive = true;

        document.getElementById("resumeStatus").textContent =
            "Loaded";

        await startCamera();

        showQuestion(data.question, 1);

        speakButton.disabled = false;
        endButton.disabled = false;
        submitButton.disabled = false;

        startButton.style.display = "none";

        message.textContent = "Interview started!";

    } catch (error) {

        message.textContent = error.message;

        startButton.disabled = false;

    }

};


// ---------------- SUBMIT ANSWER ----------------

submitButton.onclick = async () => {

    const userAnswer = answer.value.trim();

    if (!userAnswer) {

        message.textContent = "Please provide your answer.";

        return;

    }

    if (recognition && listening) {
        recognition.stop();
    }

    speechSynthesis.cancel();

    submitButton.disabled = true;
    speakButton.disabled = true;
    endButton.disabled = true;

    message.textContent = "Qwen is evaluating your answer...";

    try {

        const response = await fetch("/submit-answer", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                session_id: sessionId,

                answer: userAnswer

            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail);
        }

        if (data.completed) {

            interviewActive = false;

            showFeedback(data.feedback);

            stopCamera();

            document.getElementById("progress").textContent = "3";

            document.getElementById("progressFill").style.width = "100%";

            document.getElementById("questionBadge").textContent =
                "Interview Completed";

            message.textContent = "Interview completed!";

        } else {

            showQuestion(
                data.question,
                data.question_number
            );

            submitButton.disabled = false;
            speakButton.disabled = false;
            endButton.disabled = false;

            message.textContent = "Next question generated!";

        }

    } catch (error) {

        message.textContent = error.message;

        submitButton.disabled = false;
        speakButton.disabled = false;
        endButton.disabled = false;

    }

};


// ---------------- SHOW FEEDBACK ----------------

function showFeedback(data) {

    document.getElementById("feedback").classList.remove("hidden");

    document.getElementById("score").textContent =
        data.overall_score;

    document.getElementById("communication").textContent =
        data.communication;

    document.getElementById("technical").textContent =
        data.technical_knowledge;

    document.getElementById("alignment").textContent =
        data.resume_alignment;

    document.getElementById("suggestion").textContent =
        data.final_suggestion;

    addList("strengths", data.strengths);

    addList("improvements", data.improvements);

    document.getElementById("feedback").scrollIntoView({
        behavior: "smooth"
    });

}


function addList(id, items) {

    const list = document.getElementById(id);

    list.innerHTML = "";

    items.forEach(item => {

        const li = document.createElement("li");

        li.textContent = item;

        list.appendChild(li);

    });

}


// ---------------- END INTERVIEW ----------------

endButton.onclick = () => {

    speechSynthesis.cancel();

    if (recognition && listening) {
        recognition.stop();
    }

    interviewActive = false;

    stopCamera();

    speakButton.disabled = true;
    stopButton.disabled = true;
    submitButton.disabled = true;
    endButton.disabled = true;

    message.textContent = "Interview ended.";

};


// ---------------- INITIALIZE ----------------

setupMicrophone();
