const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");

function addMessage(text, sender) {
    const message = document.createElement("div");

    if (sender === "user") {
        message.className = "message user-message";
    } else {
        message.className = "message bot-message";
    }

    if (sender === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "avatar";
        avatar.textContent = "S";
        message.appendChild(avatar);
    }

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;

    message.appendChild(bubble);
    chatBox.appendChild(message);

    scrollToBottom();
}

function addLoadingMessage() {
    const message = document.createElement("div");
    message.className = "message bot-message";
    message.id = "loadingMessage";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "S";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = "SkinSense sedang menganalisis...";

    message.appendChild(avatar);
    message.appendChild(bubble);
    chatBox.appendChild(message);

    scrollToBottom();
}

function removeLoadingMessage() {
    const loadingMessage = document.getElementById("loadingMessage");

    if (loadingMessage) {
        loadingMessage.remove();
    }
}

function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

function quickPrompt(text) {
    userInput.value = text;
    userInput.focus();
}

function getSkinProfile() {
    const skinType = document.getElementById("skinType").value;
    const concern = document.getElementById("concern").value;
    const budget = document.getElementById("budget").value;

    return {
        skin_type: skinType,
        concern: concern,
        budget: budget
    };
}

async function sendMessage() {
    const message = userInput.value.trim();

    if (!message) {
        userInput.focus();
        return;
    }

    addMessage(message, "user");

    userInput.value = "";
    sendBtn.disabled = true;
    sendBtn.textContent = "Loading...";

    addLoadingMessage();

    const profile = getSkinProfile();

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                skin_type: profile.skin_type,
                concern: profile.concern,
                budget: profile.budget
            })
        });

        const data = await response.json();

        removeLoadingMessage();

        if (!response.ok) {
            addMessage(data.reply || "Terjadi error pada server.", "bot");
        } else {
            addMessage(data.reply, "bot");
        }

    } catch (error) {
        removeLoadingMessage();

        addMessage(
            "Terjadi error saat menghubungi server. Pastikan Flask masih berjalan dan endpoint /api/chat sudah benar.",
            "bot"
        );
    }

    sendBtn.disabled = false;
    sendBtn.textContent = "Kirim";
    userInput.focus();
}

userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

window.addEventListener("load", function() {
    userInput.focus();
});