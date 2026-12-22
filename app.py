from flask import Flask, request, jsonify, render_template_string
from groq import Groq
import os

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>CoChip AI v2.0</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
body {
    background: #080808;
    color: white;
    font-family: Arial;
    text-align: center;
    margin: 0;
    padding: 20px;
}

h1 {
    color: #00ff88;
}

#chat {
    max-width: 700px;
    height: 55vh;
    overflow-y: auto;
    margin: 20px auto;
    padding: 15px;
    border: 2px solid #00ff88;
    border-radius: 15px;
    text-align: left;
    white-space: pre-wrap;
}

.message {
    margin: 12px 0;
    padding: 10px;
    border-radius: 10px;
}

.user {
    background: #124b35;
}

.ai {
    background: #153b65;
}

form {
    display: flex;
    max-width: 700px;
    margin: auto;
    gap: 8px;
}

input {
    flex: 1;
    min-width: 0;
    padding: 12px;
    border-radius: 8px;
}

button {
    background: #00ff88;
    border: none;
    padding: 12px;
    border-radius: 8px;
    cursor: pointer;
}
</style>
</head>

<body>

<h1>COCHIP AI v2.0</h1>
<p>Created by J-Pro</p>

<div id="chat">
    <div class="message ai">
        CoChip AI: Hello! How can I help?
    </div>
</div>

<form id="form">
    <input id="message"
           placeholder="Ask CoChip AI..."
           required>
    <button id="send" type="submit">Send</button>
</form>

<script>
const chat = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("message");
const button = document.getElementById("send");

const history = [];

function addMessage(name, text, type) {
    const div = document.createElement("div");
    div.className = "message " + type;
    div.textContent = name + ": " + text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
    return div;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const text = input.value.trim();
    if (!text) return;

    addMessage("You", text, "user");
    input.value = "";
    button.disabled = true;

    const loading = addMessage(
        "CoChip AI",
        "Thinking...",
        "ai"
    );

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: text,
                history: history.slice(-10)
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Request failed"
            );
        }

        loading.textContent =
            "CoChip AI: " + data.reply;

        history.push(
            {role: "user", content: text},
            {role: "assistant", content: data.reply}
        );

    } catch (error) {
        loading.textContent =
            "CoChip AI: Sorry, something went wrong. "
            + error.message;
    }

    button.disabled = false;
    input.focus();
});
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify(
            error="Please enter a message."
        ), 400

    if len(message) > 2000:
        return jsonify(
            error="Message is too long."
        ), 400

    history = data.get("history", [])

    if not isinstance(history, list):
        history = []

    messages = [{
        "role": "system",
        "content": (
            "You are CoChip AI, a friendly and helpful "
            "AI assistant created by J-Pro. "
            "Give clear, useful answers."
        )
    }]

    for item in history[-10:]:
        if (
            isinstance(item, dict)
            and item.get("role") in ("user", "assistant")
            and isinstance(item.get("content"), str)
        ):
            messages.append({
                "role": item["role"],
                "content": item["content"][:2000]
            })

    messages.append({
        "role": "user",
        "content": message
    })

    try:
        client = Groq(
            api_key=os.environ["GROQ_API_KEY"]
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            max_completion_tokens=500
        )

        answer = response.choices[0].message.content

        return jsonify(
            reply=answer or "I couldn't generate a reply."
        )

    except Exception:
        return jsonify(
            error="The AI service is unavailable or has reached its limit."
        ), 503


if __name__ == "__main__":
    app.run()
