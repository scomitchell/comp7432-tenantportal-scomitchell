import csv
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import gradio as gr


# ============================================================
# TenantPortal - Custom ElevenLabs Conversation Interface
# ============================================================

APP_TITLE = "TenantPortal Multimodal Help"

# Public ElevenLabs agent identifier.
# This is not an API key or private credential.
ELEVENLABS_AGENT_ID = "agent_2001m9760cqtfddse2kxfcqxqctx"

REVIEW_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "unsupported_review_log.csv"
)


def log_unsupported_case(question: str, agent_response: str):
    file_exists = os.path.isfile(REVIEW_LOG_PATH)
    case_id = f"CASE-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    with open(REVIEW_LOG_PATH, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "case_id",
                "timestamp",
                "question_summary",
                "support_status",
                "reason",
                "owner",
                "status"
            ])
        writer.writerow([
            case_id,
            timestamp,
            question,
            "unsupported",
            "No approved source in TenantPortal knowledge base",
            "Property Management Ops",
            "OPEN"
        ])
    print(f"[LOGGED] {case_id} | {question} -> {REVIEW_LOG_PATH}")
    return case_id


class ExceptionLogHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        if self.path != "/log-exception":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        payload = json.loads(body) if body else {}

        case_id = log_unsupported_case(
            payload.get("question", "Unknown query"),
            payload.get("response", "")
        )

        response_bytes = json.dumps({"status": "logged", "case_id": case_id}).encode("utf-8")
        self.send_response(200)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def log_message(self, format, *args):
        return


def start_log_server():
    server = ThreadingHTTPServer(("127.0.0.1", 7862), ExceptionLogHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()


# ============================================================
# Custom CSS
# ============================================================

CUSTOM_CSS = """
/* Gradio page */
html, body {
    margin: 0 !important;
    padding: 0 !important;
    background: #f4f7fb !important;
}

.gradio-container {
    max-width: 100% !important;
    width: 100% !important;
    min-height: 100vh !important;
    margin: 0 !important;
    padding: 0 !important;
    background: #f4f7fb !important;
}

footer {
    display: none !important;
}

/* Main application */
#tp-app {
    min-height: 100vh;
    background: #f4f7fb;
    color: #172033;
    font-family: "Segoe UI", Arial, sans-serif;
}

/* Brand header */
.tp-header {
    background: linear-gradient(115deg, #102b3f, #17485a);
    color: white;
    padding: 28px 6%;
}

.tp-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 24px;
}

.tp-brand-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: #2dd4bf;
    color: #102b3f;
    font-size: 21px;
    font-weight: 800;
}

.tp-brand-name {
    font-size: 17px;
    font-weight: 750;
    letter-spacing: 1.2px;
}

.tp-brand-subtitle {
    color: #b8d2dc;
    font-size: 12px;
    margin-top: 3px;
}

.tp-header h1 {
    margin: 0;
    color: #ffffff;
    font-size: clamp(27px, 4vw, 38px);
    font-weight: 750;
    letter-spacing: -0.8px;
}

.tp-header-description {
    max-width: 720px;
    margin: 10px 0 0 0;
    color: #d5e5eb;
    font-size: 15px;
    line-height: 1.7;
}

/* Main content */
.tp-main {
    width: min(1120px, 90%);
    margin: 0 auto;
    padding: 32px 0 48px;
}

.tp-intro {
    margin-bottom: 22px;
}

.tp-intro h2 {
    margin: 0 0 8px;
    color: #172033;
    font-size: 23px;
}

.tp-intro p {
    margin: 0;
    color: #64748b;
    line-height: 1.65;
    font-size: 14px;
}

/* Help categories */
.tp-categories {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin: 22px 0 26px;
}

.tp-category {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 13px;
    padding: 17px;
}

.tp-category-icon {
    font-size: 22px;
    margin-bottom: 9px;
}

.tp-category h3 {
    color: #172033;
    font-size: 14px;
    margin: 0 0 5px;
}

.tp-category p {
    color: #64748b;
    font-size: 12px;
    line-height: 1.5;
    margin: 0;
}

/* Conversation panel */
.tp-chat-card {
    background: #ffffff;
    border: 1px solid #dce5ed;
    border-radius: 18px;
    box-shadow: 0 8px 28px rgba(20, 45, 65, 0.07);
    overflow: hidden;
}

.tp-chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 20px 24px;
    border-bottom: 1px solid #e8edf2;
}

.tp-chat-heading {
    display: flex;
    align-items: center;
    gap: 12px;
}

.tp-agent-avatar {
    width: 42px;
    height: 42px;
    display: flex;
    justify-content: center;
    align-items: center;
    border-radius: 50%;
    background: #d9f5f0;
    color: #087e72;
    font-size: 19px;
}

.tp-chat-header h3 {
    margin: 0;
    color: #172033;
    font-size: 16px;
}

.tp-chat-header p {
    margin: 4px 0 0;
    color: #64748b;
    font-size: 12px;
}

.tp-status {
    color: #64748b;
    font-size: 12px;
    text-align: right;
}

/* Message area */
.tp-messages {
    min-height: 310px;
    max-height: 480px;
    overflow-y: auto;
    padding: 24px;
    background: #fbfcfe;
}

.tp-welcome {
    max-width: 650px;
    margin: 30px auto;
    text-align: center;
    color: #64748b;
}

.tp-welcome-icon {
    font-size: 32px;
    margin-bottom: 12px;
}

.tp-welcome h3 {
    color: #172033;
    font-size: 18px;
    margin: 0 0 8px;
}

.tp-welcome p {
    font-size: 13px;
    line-height: 1.7;
    margin: 0;
}

/* Message bubbles */
.tp-message {
    display: flex;
    margin: 12px 0;
}

.tp-message.user {
    justify-content: flex-end;
}

.tp-message.agent {
    justify-content: flex-start;
}

.tp-bubble {
    max-width: 78%;
    padding: 12px 16px;
    border-radius: 15px;
    font-size: 14px;
    line-height: 1.65;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.tp-message.user .tp-bubble {
    background: #0f766e;
    color: #ffffff;
    border-bottom-right-radius: 4px;
}

.tp-message.agent .tp-bubble {
    background: #edf2f7;
    color: #172033;
    border: 1px solid #e0e7ef;
    border-bottom-left-radius: 4px;
}

/* Input area */
.tp-input-area {
    padding: 18px 22px;
    border-top: 1px solid #e8edf2;
    background: #ffffff;
}

.tp-input-row {
    display: flex;
    align-items: center;
    gap: 10px;
}

#tp-message-input {
    flex: 1;
    min-width: 0;
    height: 48px;
    padding: 0 15px;
    border: 1px solid #cbd5e1;
    border-radius: 11px;
    background: #ffffff;
    color: #172033;
    font-family: inherit;
    font-size: 14px;
    outline: none;
}

#tp-message-input::placeholder {
    color: #94a3b8;
}

#tp-message-input:focus {
    border-color: #0f766e;
    box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.12);
}

.tp-button {
    height: 46px;
    padding: 0 17px;
    border: 0;
    border-radius: 10px;
    cursor: pointer;
    font-family: inherit;
    font-size: 13px;
    font-weight: 650;
    transition: background 0.15s ease;
}

.tp-send-button {
    background: #0f766e;
    color: white;
}

.tp-send-button:hover {
    background: #115e59;
}

.tp-voice-button {
    background: #e7f4f2;
    color: #0f766e;
    border: 1px solid #b8e2dc;
}

.tp-voice-button:hover {
    background: #d5eeea;
}

.tp-end-button {
    background: #feecec;
    color: #b42318;
    border: 1px solid #f5c2c0;
}

.tp-button:disabled {
    opacity: 0.55;
    cursor: not-allowed;
}

.tp-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 13px;
}

.tp-helper-text {
    margin: 12px 0 0;
    color: #64748b;
    font-size: 11px;
    line-height: 1.6;
}

/* Footer information */
.tp-disclaimer {
    margin-top: 20px;
    padding: 15px 17px;
    background: #eaf1f6;
    border-radius: 11px;
    color: #526477;
    font-size: 12px;
    line-height: 1.65;
}

.tp-disclaimer strong {
    color: #172033 !important;
}

.tp-footer {
    padding-top: 24px;
    text-align: center;
    color: #94a3b8;
    font-size: 11px;
}

/* Mobile */
@media (max-width: 700px) {
    .tp-header {
        padding: 22px 6%;
    }

    .tp-main {
        width: 92%;
        padding-top: 23px;
    }

    .tp-categories {
        grid-template-columns: 1fr;
        gap: 9px;
    }

    .tp-chat-header {
        padding: 15px;
    }

    .tp-messages {
        padding: 15px;
        min-height: 280px;
    }

    .tp-input-area {
        padding: 13px;
    }

    .tp-input-row {
        flex-wrap: wrap;
    }

    #tp-message-input {
        flex-basis: 100%;
    }

    .tp-send-button {
        flex: 1;
    }

    .tp-voice-button {
        flex: 1;
    }

    .tp-bubble {
        max-width: 90%;
    }
}
"""


# ============================================================
# Browser-side ElevenLabs SDK integration
# ============================================================

APP_HEAD = f"""
<script type="module">
import {{ Conversation }} from
    "https://esm.sh/@elevenlabs/client";

const AGENT_ID = "{ELEVENLABS_AGENT_ID}";
const SERVER_LOCATION = "us";

let conversation = null;
let conversationMode = null;
let connectionBusy = false;
let pendingTypedMessages = [];
let lastUserQuestion = "";

function getElement(id) {{
    return document.getElementById(id);
}}

function setStatus(message) {{
    const status = getElement("tp-status");
    if (status) {{
        status.textContent = message;
    }}
}}

function addMessage(role, text) {{
    if (!text || !String(text).trim()) return;

    if (role === "user") {{
        lastUserQuestion = String(text).trim();
    }}

    const messageArea = getElement("tp-messages");
    if (!messageArea) return;

    const welcome = getElement("tp-welcome");
    if (welcome) {{
        welcome.remove();
    }}

    const lastMessage = messageArea.lastElementChild;

    // Avoid adding the same consecutive transcript twice.
    if (
        lastMessage &&
        lastMessage.dataset.role === role &&
        lastMessage.dataset.text === String(text)
    ) {{
        return;
    }}

    const wrapper = document.createElement("div");
    wrapper.className = "tp-message " + role;
    wrapper.dataset.role = role;
    wrapper.dataset.text = String(text);

    const bubble = document.createElement("div");
    bubble.className = "tp-bubble";
    bubble.textContent = String(text);

    wrapper.appendChild(bubble);
    messageArea.appendChild(wrapper);

    messageArea.scrollTop = messageArea.scrollHeight;
}}

function extractMessage(data) {{
    if (!data || typeof data !== "object") {{
        return null;
    }}

    const source = String(
        data.source || data.role || data.type || ""
    ).toLowerCase();

    let text =
        data.message ||
        data.text ||
        data.user_transcription ||
        data.agent_response ||
        "";

    if (
        !text &&
        data.user_transcription_event
    ) {{
        text = data.user_transcription_event.user_transcript || "";
    }}

    if (
        !text &&
        data.agent_response_event
    ) {{
        text = data.agent_response_event.agent_response || "";
    }}

    if (!text) return null;

    let role = "agent";

    if (
        source.includes("user") ||
        source.includes("human")
    ) {{
        role = "user";
    }}

    if (
        source.includes("ai") ||
        source.includes("agent") ||
        source.includes("assistant")
    ) {{
        role = "agent";
    }}

    return {{ role, text: String(text) }};
}}

function handleSDKMessage(data) {{
    const parsed = extractMessage(data);
    if (!parsed) return;

    if (parsed.role === "user") {{
        const matchingIndex = pendingTypedMessages.indexOf(
            parsed.text
        );

        if (matchingIndex !== -1) {{
            pendingTypedMessages.splice(matchingIndex, 1);
            return;
        }}
    }}

    addMessage(parsed.role, parsed.text);

    const lowerText = parsed.text.toLowerCase();
    const isAbstention =
        lowerText.includes("do not have that in the approved") ||
        lowerText.includes("don't have that in the approved") ||
        lowerText.includes("approved tenantportal reference documents") ||
        lowerText.includes("cannot verify");

    if (parsed.role === "agent" && isAbstention) {{
        fetch("http://127.0.0.1:7862/log-exception", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{
                question: lastUserQuestion || "Unknown query",
                response: parsed.text
            }})
        }})
        .then(res => res.json())
        .then(result => {{
            if (result.case_id) {{
                setStatus("Logged for staff review (" + result.case_id + ")");
            }}
        }})
        .catch(err => console.error("Failed to log exception:", err));
    }}
}}

function createSessionOptions(isVoice) {{
    const options = {{
        agentId: AGENT_ID,
        serverLocation: SERVER_LOCATION,

        onConnect: () => {{
            setStatus(
                isVoice
                    ? "Voice conversation connected"
                    : "Chat connected"
            );
        }},

        onDisconnect: () => {{
            conversation = null;
            conversationMode = null;
            connectionBusy = false;
            setStatus("Disconnected");
        }},

        onMessage: (message) => {{
            handleSDKMessage(message);
        }},

        onError: (error) => {{
            console.error("ElevenLabs error:", error);
            setStatus("Conversation error. Please try again.");
        }},

        onStatusChange: (status) => {{
            if (typeof status === "string") {{
                setStatus(status);
            }} else if (status && status.status) {{
                setStatus(status.status);
            }}
        }},

        onModeChange: (mode) => {{
            if (mode && mode.mode === "speaking") {{
                setStatus("TenantPortal is responding");
            }} else if (isVoice) {{
                setStatus("Listening");
            }}
        }}
    }};

    // Text chat does not request microphone access.
    if (!isVoice) {{
        options.overrides = {{
            conversation: {{
                textOnly: true
            }}
        }};
    }}

    return options;
}}

async function endCurrentSession() {{
    if (!conversation) return;

    const oldConversation = conversation;

    conversation = null;
    conversationMode = null;

    try {{
        await oldConversation.endSession();
    }} catch (error) {{
        console.error("Unable to end conversation:", error);
    }}
}}

async function startSession(isVoice) {{
    if (connectionBusy) return false;

    connectionBusy = true;
    setStatus(
        isVoice
            ? "Requesting microphone and connecting..."
            : "Connecting to TenantPortal..."
    );

    try {{
        if (conversation) {{
            await endCurrentSession();
        }}

        const options = createSessionOptions(isVoice);

        conversation = await Conversation.startSession(options);
        conversationMode = isVoice ? "voice" : "text";

        setStatus(
            isVoice
                ? "Voice conversation connected"
                : "Chat connected"
        );

        return true;

    }} catch (error) {{
        console.error("Unable to start ElevenLabs session:", error);

        conversation = null;
        conversationMode = null;

        setStatus(
            isVoice
                ? "Could not start voice. Check microphone permission."
                : "Could not connect. Please try again."
        );

        return false;

    }} finally {{
        connectionBusy = false;
    }}
}}

async function sendMessage() {{
    const input = getElement("tp-message-input");
    const sendButton = getElement("tp-send-button");

    if (!input || connectionBusy) return;

    const message = input.value.trim();

    if (!message) return;

    if (!conversation || conversationMode !== "text") {{
        const connected = await startSession(false);

        if (!connected) return;
    }}

    if (!conversation) {{
        setStatus("The conversation is not connected.");
        return;
    }}

    input.value = "";

    // Display the user's typed message immediately.
    addMessage("user", message);
    pendingTypedMessages.push(message);

    if (sendButton) sendButton.disabled = true;

    try {{
        conversation.sendUserMessage(message);
        setStatus("Message sent. Waiting for response...");

    }} catch (error) {{
        console.error("Unable to send message:", error);
        setStatus("Unable to send message. Please try again.");
        pendingTypedMessages.pop();

    }} finally {{
        if (sendButton) sendButton.disabled = false;
    }}
}}

async function toggleVoice() {{
    const voiceButton = getElement("tp-voice-button");

    if (conversation && conversationMode === "voice") {{
        await endCurrentSession();

        if (voiceButton) {{
            voiceButton.textContent = "Start voice chat";
        }}

        setStatus("Voice conversation ended");
        return;
    }}

    const connected = await startSession(true);

    if (connected && voiceButton) {{
        voiceButton.textContent = "End voice chat";
    }}
}}

async function endConversation() {{
    await endCurrentSession();

    const voiceButton = getElement("tp-voice-button");

    if (voiceButton) {{
        voiceButton.textContent = "Start voice chat";
    }}

    setStatus("Conversation ended");
}}

// Make the interface functions available to the page buttons.
window.tenantPortalSendMessage = sendMessage;
window.tenantPortalToggleVoice = toggleVoice;
window.tenantPortalEndConversation = endConversation;


// Wait until Gradio has rendered the application HTML.
function initializeTenantPortal() {{
    const root = getElement("tp-app");

    if (!root || root.dataset.initialized === "true") {{
        return;
    }}

    root.dataset.initialized = "true";

    const input = getElement("tp-message-input");

    if (input) {{
        input.addEventListener("keydown", (event) => {{
            if (event.key === "Enter" && !event.shiftKey) {{
                event.preventDefault();
                sendMessage();
            }}
        }});
    }}

    setStatus("Ready to help");
}}

if (document.readyState === "loading") {{
    document.addEventListener(
        "DOMContentLoaded",
        initializeTenantPortal
    );
}} else {{
    initializeTenantPortal();
}}

const observer = new MutationObserver(() => {{
    initializeTenantPortal();
}});

observer.observe(document.documentElement, {{
    childList: true,
    subtree: true
}});
</script>
"""


# ============================================================
# TenantPortal HTML
# ============================================================

APP_HTML = """
<div id="tp-app">

    <header class="tp-header">

        <div class="tp-brand">
            <div class="tp-brand-icon">T</div>

            <div>
                <div class="tp-brand-name">TENANTPORTAL</div>
                <div class="tp-brand-subtitle">
                    Resident Information & Assistance
                </div>
            </div>
        </div>

        <h1>TenantPortal Multimodal Help</h1>

        <p class="tp-header-description">
            Your building information and resident assistance,
            in one place. Ask questions about lease information,
            building amenities, and maintenance procedures.
        </p>

    </header>


    <main class="tp-main">

        <section class="tp-intro">

            <h2>How can we help today?</h2>

            <p>
                Connect with the TenantPortal assistant.
                Type your question in the chat below or choose
                voice chat to speak with the assistant.
            </p>

        </section>


        <section class="tp-categories">

            <article class="tp-category">
                <div class="tp-category-icon">📋</div>
                <h3>Lease Information</h3>
                <p>
                    Ask general questions about lease information
                    and tenant procedures.
                </p>
            </article>

            <article class="tp-category">
                <div class="tp-category-icon">🏢</div>
                <h3>Building Amenities</h3>
                <p>
                    Ask about available building amenities
                    and their procedures.
                </p>
            </article>

            <article class="tp-category">
                <div class="tp-category-icon">🔧</div>
                <h3>Maintenance Procedures</h3>
                <p>
                    Ask general questions about maintenance
                    requests and procedures.
                </p>
            </article>

        </section>


        <section class="tp-chat-card">

            <div class="tp-chat-header">

                <div class="tp-chat-heading">

                    <div class="tp-agent-avatar">💬</div>

                    <div>
                        <h3>Ask TenantPortal</h3>
                        <p>AI-powered resident assistance</p>
                    </div>

                </div>

                <div
                    id="tp-status"
                    class="tp-status"
                    aria-live="polite">
                    Ready to help
                </div>

            </div>


            <div
                id="tp-messages"
                class="tp-messages"
                role="log"
                aria-live="polite">

                <div id="tp-welcome" class="tp-welcome">

                    <div class="tp-welcome-icon">👋</div>

                    <h3>Welcome to TenantPortal</h3>

                    <p>
                        Enter your question below to get started.
                        You can also choose voice chat if you prefer
                        speaking with the assistant.
                    </p>

                </div>

            </div>


            <div class="tp-input-area">

                <div class="tp-input-row">

                    <input
                        id="tp-message-input"
                        type="text"
                        placeholder="Type your question here..."
                        aria-label="Your message"
                        autocomplete="off"
                    />

                    <button
                        id="tp-send-button"
                        class="tp-button tp-send-button"
                        type="button"
                        onclick="window.tenantPortalSendMessage()">
                        Send
                    </button>

                </div>


                <div class="tp-controls">

                    <button
                        id="tp-voice-button"
                        class="tp-button tp-voice-button"
                        type="button"
                        onclick="window.tenantPortalToggleVoice()">
                        🎙️ Start voice chat
                    </button>

                    <button
                        id="tp-end-button"
                        class="tp-button tp-end-button"
                        type="button"
                        onclick="window.tenantPortalEndConversation()">
                        End conversation
                    </button>

                </div>


                <p class="tp-helper-text">
                    Text chat starts when you send your first message.
                    Voice chat requires microphone permission.
                    You can end a conversation at any time.
                </p>

            </div>

        </section>


        <aside class="tp-disclaimer">
            <strong>Important information:</strong>
            TenantPortal is an informational assistant.
            Responses depend on the information configured
            for the ElevenLabs agent. If the assistant cannot
            verify an answer, do not treat its response as
            an authoritative lease or property-management decision.
        </aside>


        <footer class="tp-footer">
            TenantPortal &middot; Resident Information & Assistance
        </footer>

    </main>

</div>
"""


# ============================================================
# Gradio application
# ============================================================

with gr.Blocks(
    title=APP_TITLE,
    css=CUSTOM_CSS,
    head=APP_HEAD,
    theme=gr.themes.Soft(
        primary_hue="teal",
        secondary_hue="slate",
        neutral_hue="slate"
    )
) as demo:

    gr.HTML(APP_HTML)


# ============================================================
# Run locally
# ============================================================

if __name__ == "__main__":
    start_log_server()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7861,
        share=False
    )