const startButton = document.getElementById("startButton");
const speakButton = document.getElementById("speakButton");
const stopButton = document.getElementById("stopButton");
const submitButton = document.getElementById("submitButton");
const endButton = document.getElementById("endButton");

const answer = document.getElementById("answer");
const question = document.getElementById("question");
const message = document.getElementById("message");
const aiVideoTile = document.getElementById("aiVideoTile");
const micBadge = document.getElementById("micBadge");
const callTimerEl = document.getElementById("callTimer");
const liveDot = document.getElementById("liveDot");

let sessionId = null;
let cameraStream = null;
let recognition = null;
let listening = false;
let currentQuestion = "";
let interviewActive = false;
let speechSequence = 0;
let callSeconds = 0;
let callTimerId = null;


// ==========================================
// CALL TIMER
// ==========================================

function formatDuration(sec) {
    const m = String(Math.floor(sec / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${m}:${s}`;
}

function startCallTimer() {
    stopCallTimer(true);
    liveDot.classList.add("active");
    callTimerId = setInterval(() => {
        callSeconds++;
        callTimerEl.textContent = formatDuration(callSeconds);
    }, 1000);
}

function stopCallTimer(reset) {
    if (callTimerId) {
        clearInterval(callTimerId);
        callTimerId = null;
    }
    liveDot.classList.remove("active");
    if (reset) {
        callSeconds = 0;
        callTimerEl.textContent = "00:00";
    }
}


// ==========================================
// AI SPEAKING FUNCTION
// ==========================================

function speakText(text) {
    return new Promise((resolve) => {
        if (!text || !("speechSynthesis" in window)) {
            resolve();
            return;
        }

        speechSynthesis.cancel();

        const voice = new SpeechSynthesisUtterance(text);
        voice.lang = "en-IN";
        voice.rate = 0.95;
        voice.pitch = 1;

        voice.onstart = () => {
            aiVideoTile.classList.add("speaking");
            document.getElementById("aiStatus").textContent = "AI is speaking...";
        };

        voice.onend = () => {
            aiVideoTile.classList.remove("speaking");
            document.getElementById("aiStatus").textContent = "Waiting for your answer";
            resolve();
        };

        voice.onerror = () => {
            aiVideoTile.classList.remove("speaking");
            resolve();
        };

        speechSynthesis.speak(voice);
    });
}


// ==========================================
// CASUAL TALK THEN QUESTION
// ==========================================

async function speakCasualThenQuestion(casualTalk, actualQuestion, number) {
    const sequence = ++speechSequence;

    // Hide the question while casual conversation is spoken.
    currentQuestion = "";
    question.textContent = "";
    document.getElementById("questionBadge").textContent = "AI Interviewer";
    document.getElementById("aiStatus").textContent = "Having a conversation...";
    message.textContent = "";

    // Casual conversation is spoken but never displayed.
    await speakText(casualTalk);

    // Stop if interview has ended or another speech sequence started.
    if (!interviewActive || sequence !== speechSequence) {
        return;
    }

    // Now display the actual technical question.
    showQuestion(actualQuestion, number);
}


// ==========================================
// AI SPEAKS QUESTION
// ==========================================

function speakQuestion(text) {
    return speakText(text);
}

document.getElementById("repeatButton").onclick = () => {
    if (currentQuestion) {
        speakQuestion(currentQuestion);
    }
};

document.getElementById("stopVoiceButton").onclick = () => {
    speechSynthesis.cancel();
    aiVideoTile.classList.remove("speaking");
};


// ==========================================
// SHOW QUESTION
// ==========================================

function showQuestion(text, number) {
    currentQuestion = text;
    question.textContent = text;
    document.getElementById("questionBadge").textContent = `Question ${number} / 3`;
    document.getElementById("progress").textContent = number - 1;
    document.getElementById("progressFill").style.width = ((number - 1) / 3) * 100 + "%";

    for (let i = 1; i <= 3; i++) {
        document.getElementById("step" + i).classList.toggle("active", i === number);
        document.getElementById("step" + i).classList.toggle("done", i < number);
    }

    answer.value = "";
    document.getElementById("repeatButton").disabled = false;
    document.getElementById("stopVoiceButton").disabled = false;

    // AI asks the question only after casual talk finishes.
    speakQuestion(text);
}


// ==========================================
// CAMERA
// ==========================================

async function startCamera() {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: false,
        });
        document.getElementById("camera").srcObject = cameraStream;
        document.getElementById("cameraPlaceholder").style.display = "none";
    } catch (error) {
        message.textContent = "Camera permission not available. You can continue without video.";
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach((track) => track.stop());
        cameraStream = null;
    }
    document.getElementById("camera").srcObject = null;
    document.getElementById("cameraPlaceholder").style.display = "flex";
}


// ==========================================
// SPEECH RECOGNITION
// ==========================================

function setupMicrophone() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        speakButton.disabled = true;
        message.textContent = "Speech recognition is not supported. You can type your answers.";
        return;
    }

    recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onstart = () => {
        listening = true;
        document.getElementById("recordingStatus").textContent = "Listening...";
        micBadge.textContent = "Mic on";
        micBadge.classList.add("listening");
    };

    recognition.onresult = (event) => {
        let text = "";
        for (let i = 0; i < event.results.length; i++) {
            text += event.results[i][0].transcript + " ";
        }
        answer.value = text.trim();
    };

    recognition.onend = () => {
        listening = false;
        document.getElementById("recordingStatus").textContent = "Not recording";
        micBadge.textContent = "Mic off";
        micBadge.classList.remove("listening");
        speakButton.disabled = !interviewActive;
        stopButton.disabled = true;
    };

    recognition.onerror = (event) => {
        message.textContent = "Microphone error: " + event.error;
    };
}

// START SPEAKING
speakButton.onclick = () => {
    if (recognition && !listening && interviewActive) {
        try {
            recognition.start();
            speakButton.disabled = true;
            stopButton.disabled = false;
        } catch (error) {
            message.textContent = "Microphone is already active.";
        }
    }
};

// STOP SPEAKING
stopButton.onclick = () => {
    if (recognition && listening) {
        recognition.stop();
    }
};


// ==========================================
// START INTERVIEW
// ==========================================

startButton.onclick = async () => {
    startButton.disabled = true;
    message.textContent = "Qwen is reading your resume...";

    try {
        const response = await fetch("/start-interview", {
            method: "POST",
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to start interview.");
        }

        sessionId = data.session_id;
        interviewActive = true;
        document.getElementById("resumeStatus").textContent = data.resume_file || "Loaded";

        await startCamera();
        startCallTimer();

        await speakCasualThenQuestion(
            data.casual_talk,
            data.question,
            data.question_number
        );

        if (!interviewActive) {
            return;
        }

        speakButton.disabled = false;
        endButton.disabled = false;
        submitButton.disabled = false;
        startButton.style.display = "none";
        message.textContent = "Interview started!";
    } catch (error) {
        message.textContent = error.message;
        startButton.disabled = false;
        interviewActive = false;
        stopCallTimer(true);
        stopCamera();
    }
};


// ==========================================
// SUBMIT ANSWER
// ==========================================

submitButton.onclick = async () => {
    const userAnswer = answer.value.trim();

    if (!userAnswer) {
        message.textContent = "Please provide your answer.";
        return;
    }

    if (!sessionId) {
        message.textContent = "Please start the interview first.";
        return;
    }

    if (recognition && listening) {
        recognition.stop();
    }

    speechSynthesis.cancel();
    aiVideoTile.classList.remove("speaking");

    submitButton.disabled = true;
    speakButton.disabled = true;
    endButton.disabled = true;
    message.textContent = "AI is processing your answer...";

    try {
        const response = await fetch("/submit-answer", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                session_id: sessionId,
                answer: userAnswer,
            }),
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to submit answer.");
        }

        if (data.completed) {
            interviewActive = false;
            stopCallTimer(false);
            stopCamera();

            document.getElementById("progress").textContent = "3";
            document.getElementById("progressFill").style.width = "100%";
            for (let i = 1; i <= 3; i++) {
                document.getElementById("step" + i).classList.remove("active");
                document.getElementById("step" + i).classList.add("done");
            }
            document.getElementById("questionBadge").textContent = "Interview Completed";
            message.textContent = "Interview completed!";

            submitButton.disabled = true;
            speakButton.disabled = true;
            stopButton.disabled = true;
            endButton.disabled = true;

            showFeedback(data.feedback);

            await speakText(data.closing_talk);
            if (data.feedback.spoken_feedback) {
                await speakText(data.feedback.spoken_feedback);
            }

            document.getElementById("aiStatus").textContent = "Interview completed";
            message.textContent = "Your interview feedback is ready.";
        } else {
            await speakCasualThenQuestion(
                data.casual_talk,
                data.question,
                data.question_number
            );

            if (!interviewActive) {
                return;
            }

            submitButton.disabled = false;
            speakButton.disabled = false;
            endButton.disabled = false;
            message.textContent = "Your next question is ready.";
        }
    } catch (error) {
        message.textContent = error.message;
        submitButton.disabled = false;
        speakButton.disabled = false;
        endButton.disabled = false;
    }
};


// ==========================================
// SHOW FEEDBACK
// ==========================================

function showFeedback(data) {
    document.getElementById("feedbackOverlay").classList.remove("hidden");
    document.getElementById("feedback").classList.remove("hidden");
    document.getElementById("score").textContent = data.overall_score;
    document.getElementById("communication").textContent = data.communication;
    document.getElementById("technical").textContent = data.technical_knowledge;
    document.getElementById("alignment").textContent = data.resume_alignment;
    document.getElementById("suggestion").textContent = data.final_suggestion;

    const breakdownEl = document.getElementById("breakdownGrid");
    breakdownEl.innerHTML = "";
    if (data.score_breakdown) {
        const labels = [
            ["technical_knowledge", "Technical Knowledge", 35],
            ["answer_correctness", "Answer Correctness", 25],
            ["problem_solving", "Problem Solving", 15],
            ["communication", "Communication", 10],
            ["resume_alignment", "Resume Alignment", 10],
            ["confidence_clarity", "Confidence & Clarity", 5],
        ];
        labels.forEach(([key, label, max]) => {
            if (data.score_breakdown[key] === undefined) return;
            const item = document.createElement("div");
            item.className = "breakdown-item";
            const s = document.createElement("span");
            s.textContent = label;
            const st = document.createElement("strong");
            st.textContent = `${data.score_breakdown[key]} / ${max}`;
            item.appendChild(s);
            item.appendChild(st);
            breakdownEl.appendChild(item);
        });
    }

    addList("strengths", data.strengths);
    addList("improvements", data.improvements);
}


// ==========================================
// ADD FEEDBACK LIST
// ==========================================

function addList(id, items) {
    const list = document.getElementById(id);
    list.innerHTML = "";

    if (!Array.isArray(items)) {
        return;
    }

    items.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}


// ==========================================
// END INTERVIEW
// ==========================================

endButton.onclick = () => {
    speechSequence++;
    speechSynthesis.cancel();
    aiVideoTile.classList.remove("speaking");
    stopCallTimer(false);

    if (recognition && listening) {
        recognition.stop();
    }

    interviewActive = false;
    stopCamera();

    speakButton.disabled = true;
    stopButton.disabled = true;
    submitButton.disabled = true;
    endButton.disabled = true;
    document.getElementById("repeatButton").disabled = true;
    document.getElementById("stopVoiceButton").disabled = true;
    document.getElementById("aiStatus").textContent = "Interview ended";
    message.textContent = "Interview ended.";
};


// ==========================================
// INITIALIZE
// ==========================================

setupMicrophone();

document.getElementById("reset").addEventListener("click", function () {
    location.reload();
});
