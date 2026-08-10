import json
import os
import re

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

from ai_router import ask_ai

app = Flask(__name__)
CORS(app)

AGENTS_FILE = "agents.json"


# =========================================================
# AGENT FILE FUNCTIONS
# =========================================================

def load_agents():
    if not os.path.exists(AGENTS_FILE):
        return []

    try:
        with open(AGENTS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


def save_agents(agents):
    with open(AGENTS_FILE, "w", encoding="utf-8") as file:
        json.dump(agents, file, indent=4, ensure_ascii=False)


# =========================================================
# CREATE AGENT
# =========================================================

def create_agent(name, role, instructions, tools=None):

    agents = load_agents()

    new_agent = {
        "name": name,
        "role": role,
        "instructions": instructions,
        "tools": tools or []
    }

    agents.append(new_agent)
    save_agents(agents)

    return new_agent


# =========================================================
# AI CHAT PROMPT
# =========================================================

def normal_ai_chat(message):

    prompt = f"""
You are a helpful AI assistant.

Answer the user's question naturally and clearly.

User:
{message}
"""

    return ask_ai(prompt)


# =========================================================
# AGENT CREATION DETECTION
# =========================================================

def detect_agent_creation(message):

    text = message.lower().strip()

    keywords = [
        "agent banao",
        "agent bana",
        "agent create",
        "create agent",
        "new agent",
        "agent banana hai",
        "agent bnado",
        "agent bana do"
    ]

    return any(keyword in text for keyword in keywords)


# =========================================================
# AI GENERATE AGENT DETAILS
# =========================================================

def generate_agent_details(user_message):

    prompt = f"""
The user wants to create an AI agent.

User request:
{user_message}

Create the best agent configuration based on the request.

Return ONLY valid JSON.

Required format:

{{
    "name": "Agent Name",
    "role": "Agent Role",
    "instructions": "Detailed instructions for the agent",
    "tools": []
}}

Available tools:

calculator
get_current_time
seo_audit
wordpress_connection_test
wordpress_get_site_data
wordpress_seo_analyzer

Rules:

- Only select tools that are actually useful.
- Do not invent tool names.
- If the user asks for SEO audit, use seo_audit.
- If the user asks for WordPress SEO, use:
  wordpress_connection_test
  wordpress_get_site_data
  wordpress_seo_analyzer
- If no tool is needed, return [].
- Return JSON only.
"""

    response = ask_ai(prompt)

    cleaned = response.strip()

    cleaned = cleaned.replace("```json", "")
    cleaned = cleaned.replace("```", "")
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)

    except Exception:

        # Fallback agent
        return {
            "name": "Custom AI Agent",
            "role": "AI Assistant",
            "instructions": user_message,
            "tools": []
        }


# =========================================================
# AGENT CHAT
# =========================================================

def chat_with_selected_agent(agent, message):

    tools = agent.get("tools", [])

    prompt = f"""
You are an AI agent created by the user.

Agent Name:
{agent.get("name", "")}

Agent Role:
{agent.get("role", "")}

Agent Instructions:
{agent.get("instructions", "")}

Available Tools:
{", ".join(tools) if tools else "No tools"}

User Message:
{message}

Rules:

1. Follow the agent instructions.
2. Do not invent information.
3. If tools are available, explain what can be done with them.
4. Never claim that a website was changed unless a real
   modification tool actually performed the change.
5. Current WordPress tools are READ-ONLY.
6. Give useful and practical answers.
"""

    return ask_ai(prompt)


# =========================================================
# MAIN PAGE
# =========================================================

HTML = r"""
<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>AI Agent Builder</title>

<style>

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: Arial, Helvetica, sans-serif;
    background: #212121;
    color: #ffffff;
    height: 100vh;
    overflow: hidden;
}


/* ==============================
   APP
============================== */

.app {
    display: flex;
    height: 100vh;
}


/* ==============================
   SIDEBAR
============================== */

.sidebar {
    width: 260px;
    background: #171717;
    border-right: 1px solid #303030;
    display: flex;
    flex-direction: column;
    padding: 15px;
}

.logo {
    font-size: 20px;
    font-weight: bold;
    padding: 12px;
    margin-bottom: 15px;
}

.new-chat {
    background: #2f2f2f;
    border: 1px solid #444;
    color: white;
    padding: 12px;
    border-radius: 8px;
    cursor: pointer;
    margin-bottom: 20px;
    font-size: 14px;
}

.new-chat:hover {
    background: #3a3a3a;
}

.agent-title {
    color: #999;
    font-size: 12px;
    margin: 10px;
    text-transform: uppercase;
}

.agent-list {
    overflow-y: auto;
}

.agent-item {
    padding: 11px;
    border-radius: 7px;
    cursor: pointer;
    margin-bottom: 4px;
    font-size: 14px;
}

.agent-item:hover {
    background: #2f2f2f;
}

.agent-item.active {
    background: #343434;
}


/* ==============================
   MAIN
============================== */

.main {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}


/* ==============================
   HEADER
============================== */

.header {
    height: 60px;
    border-bottom: 1px solid #303030;
    display: flex;
    align-items: center;
    padding: 0 20px;
    font-weight: bold;
}

.header span {
    color: #aaa;
    margin-left: 8px;
    font-weight: normal;
}


/* ==============================
   CHAT
============================== */

.chat {
    flex: 1;
    overflow-y: auto;
    padding: 30px 15%;
}

.welcome {
    text-align: center;
    margin-top: 18vh;
}

.welcome h1 {
    font-size: 32px;
    margin-bottom: 12px;
}

.welcome p {
    color: #aaa;
}


/* ==============================
   MESSAGES
============================== */

.message {
    display: flex;
    margin-bottom: 25px;
    line-height: 1.6;
}

.message.user {
    justify-content: flex-end;
}

.message-bubble {
    max-width: 80%;
    padding: 12px 16px;
    border-radius: 12px;
    white-space: pre-wrap;
}

.user .message-bubble {
    background: #2f2f2f;
}

.assistant .message-bubble {
    background: transparent;
}


/* ==============================
   INPUT
============================== */

.input-area {
    padding: 15px 15%;
    border-top: 1px solid #303030;
}

.input-box {
    background: #2f2f2f;
    border: 1px solid #444;
    border-radius: 14px;
    display: flex;
    align-items: flex-end;
    padding: 10px;
}

.input-box textarea {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: white;
    resize: none;
    font-size: 15px;
    max-height: 150px;
    padding: 8px;
}

.send-btn {
    width: 40px;
    height: 40px;
    border: none;
    border-radius: 8px;
    background: #ffffff;
    color: #000;
    cursor: pointer;
    font-size: 18px;
}

.send-btn:hover {
    background: #ddd;
}

.send-btn:disabled {
    opacity: 0.4;
    cursor: default;
}

.bottom-text {
    text-align: center;
    color: #777;
    font-size: 11px;
    margin-top: 8px;
}


/* ==============================
   MOBILE
============================== */

@media (max-width: 700px) {

    .sidebar {
        display: none;
    }

    .chat {
        padding: 20px 12px;
    }

    .input-area {
        padding: 10px;
    }

    .message-bubble {
        max-width: 90%;
    }

    .welcome {
        margin-top: 20vh;
    }

    .welcome h1 {
        font-size: 25px;
    }

}

</style>

</head>


<body>

<div class="app">


    <!-- SIDEBAR -->

    <aside class="sidebar">

        <div class="logo">
            AI Agent Builder
        </div>

        <button class="new-chat"
                onclick="newChat()">
            + New Chat
        </button>

        <div class="agent-title">
            Your Agents
        </div>

        <div id="agentList"
             class="agent-list">
        </div>

    </aside>


    <!-- MAIN -->

    <main class="main">


        <header class="header">

            <div>
                AI Agent Builder
                <span id="currentAgent">
                    General AI
                </span>
            </div>

        </header>


        <!-- CHAT -->

        <section id="chat"
                 class="chat">

            <div class="welcome"
                 id="welcome">

                <h1>
                    How can I help you?
                </h1>

                <p>
                    Chat normally or ask me to create an AI agent.
                </p>

            </div>

        </section>


        <!-- INPUT -->

        <div class="input-area">

            <div class="input-box">

                <textarea
                    id="messageInput"
                    rows="1"
                    placeholder="Message AI Agent Builder..."
                    onkeydown="handleKey(event)">
                </textarea>

                <button
                    id="sendButton"
                    class="send-btn"
                    onclick="sendMessage()">

                    ↑

                </button>

            </div>

            <div class="bottom-text">
                AI Agent Builder
            </div>

        </div>

    </main>

</div>


<script>

let selectedAgent = null;


/* =================================
   LOAD AGENTS
================================= */

async function loadAgents() {

    const response =
        await fetch("/api/agents");

    const agents =
        await response.json();

    const list =
        document.getElementById("agentList");

    list.innerHTML = "";

    agents.forEach((agent, index) => {

        const item =
            document.createElement("div");

        item.className = "agent-item";

        item.innerText =
            agent.name;

        item.onclick = function() {

            selectedAgent = index;

            document
                .querySelectorAll(".agent-item")
                .forEach(el =>
                    el.classList.remove("active")
                );

            item.classList.add("active");

            document.getElementById(
                "currentAgent"
            ).innerText =
                agent.name;

            addMessage(
                "assistant",
                "Selected agent: " +
                agent.name
            );
        };

        list.appendChild(item);

    });
}


/* =================================
   ADD MESSAGE
================================= */

function addMessage(type, text) {

    document.getElementById(
        "welcome"
    ).style.display = "none";

    const chat =
        document.getElementById("chat");

    const message =
        document.createElement("div");

    message.className =
        "message " + type;

    const bubble =
        document.createElement("div");

    bubble.className =
        "message-bubble";

    bubble.innerText =
        text;

    message.appendChild(bubble);

    chat.appendChild(message);

    chat.scrollTop =
        chat.scrollHeight;
}


/* =================================
   SEND MESSAGE
================================= */

async function sendMessage() {

    const input =
        document.getElementById(
            "messageInput"
        );

    const button =
        document.getElementById(
            "sendButton"
        );

    const message =
        input.value.trim();

    if (!message)
        return;

    addMessage(
        "user",
        message
    );

    input.value = "";

    button.disabled = true;

    addMessage(
        "assistant",
        "Thinking..."
    );

    const thinkingMessage =
        document.querySelector(
            ".message.assistant:last-child .message-bubble"
        );

    try {

        const response =
            await fetch(
                "/api/chat",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        message: message,
                        agent_index:
                            selectedAgent
                    })
                }
            );

        const data =
            await response.json();

        thinkingMessage.innerText =
            data.reply;

        if (data.agent_created) {

            await loadAgents();

            document.getElementById(
                "currentAgent"
            ).innerText =
                data.agent.name;

        }

    }

    catch(error) {

        thinkingMessage.innerText =
            "Error: " + error;

    }

    button.disabled = false;

    input.focus();
}


/* =================================
   ENTER KEY
================================= */

function handleKey(event) {

    if (
        event.key === "Enter" &&
        !event.shiftKey
    ) {

        event.preventDefault();

        sendMessage();

    }

}


/* =================================
   NEW CHAT
================================= */

function newChat() {

    document.getElementById(
        "chat"
    ).innerHTML = `
        <div class="welcome" id="welcome">
            <h1>How can I help you?</h1>
            <p>Chat normally or ask me to create an AI agent.</p>
        </div>
    `;

    selectedAgent = null;

    document.getElementById(
        "currentAgent"
    ).innerText =
        "General AI";

}


/* =================================
   START
================================= */

loadAgents();

</script>

</body>

</html>
"""


# =========================================================
# HOME ROUTE
# =========================================================

@app.route("/")
def home():
    return render_template_string(HTML)


# =========================================================
# GET AGENTS
# =========================================================

@app.route("/api/agents", methods=["GET"])
def get_agents():

    return jsonify(load_agents())


# =========================================================
# CHAT API
# =========================================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json()

    if not data:
        return jsonify({
            "reply": "Invalid request."
        }), 400

    message = data.get("message", "").strip()

    agent_index = data.get("agent_index")

    if not message:

        return jsonify({
            "reply": "Please enter a message."
        }), 400


    # =====================================================
    # CREATE AGENT
    # =====================================================

    if detect_agent_creation(message):

        try:

            agent_data = generate_agent_details(
                message
            )

            agent = create_agent(
                agent_data.get(
                    "name",
                    "Custom AI Agent"
                ),

                agent_data.get(
                    "role",
                    "AI Assistant"
                ),

                agent_data.get(
                    "instructions",
                    message
                ),

                agent_data.get(
                    "tools",
                    []
                )
            )

            reply = f"""
Agent successfully created.

Name:
{agent['name']}

Role:
{agent['role']}

Instructions:
{agent['instructions']}

Tools:
{', '.join(agent['tools']) if agent['tools'] else 'No tools'}

You can now select this agent from the sidebar and chat with it.
"""

            return jsonify({
                "reply": reply,
                "agent_created": True,
                "agent": agent
            })


        except Exception as error:

            return jsonify({
                "reply":
                    "Agent create nahi ho paya.\n\n"
                    + str(error)
            })


    # =====================================================
    # SELECTED AGENT CHAT
    # =====================================================

    if agent_index is not None:

        try:

            agents = load_agents()

            index = int(agent_index)

            if (
                index >= 0
                and index < len(agents)
            ):

                agent = agents[index]

                reply = chat_with_selected_agent(
                    agent,
                    message
                )

                return jsonify({
                    "reply": reply,
                    "agent_created": False
                })

        except Exception:
            pass


    # =====================================================
    # NORMAL AI CHAT
    # =====================================================

    try:

        reply = normal_ai_chat(
            message
        )

        return jsonify({
            "reply": reply,
            "agent_created": False
        })

    except Exception as error:

        return jsonify({
            "reply":
                "AI Error:\n" +
                str(error)
        })


# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":

    print("""
==============================
       AI AGENT BUILDER
==============================

Open in browser:

http://127.0.0.1:5000

For phone on same Wi-Fi:

http://YOUR-PC-IP:5000

==============================
""")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )