import streamlit as st
import google.generativeai as genai
from google import genai as genai2
from google.genai import types
import base64
import io
import re

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Kolam AI",
    page_icon="🪔",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,600;1,300&family=Outfit:wght@300;400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:       #0e0c0a;
  --surface:  #181410;
  --card:     #1f1a14;
  --border:   #2e2518;
  --gold:     #c9922a;
  --gold2:    #e8c06a;
  --cream:    #f0e8d8;
  --muted:    #7a6a50;
  --red:      #c45a3a;
}

html, body, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .main { background: var(--bg) !important; }

[data-testid="stHeader"],
[data-testid="stToolbar"],
footer { display: none !important; }

/* ── Layout shell ── */
.app-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 860px;
  margin: 0 auto;
  padding: 0 1rem;
}

/* ── Header ── */
.site-header {
  text-align: center;
  padding: 2rem 0 1rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 0.5rem;
  flex-shrink: 0;
}
.site-header h1 {
  font-family: 'Cormorant Garamond', serif;
  font-size: clamp(2rem, 5vw, 3.2rem);
  font-weight: 600;
  color: var(--gold2);
  letter-spacing: 0.04em;
}
.site-header p {
  font-family: 'Outfit', sans-serif;
  font-size: 0.88rem;
  color: var(--muted);
  margin-top: 0.3rem;
  font-weight: 300;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

/* ── Suggestion chips ── */
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  justify-content: center;
  padding: 0.75rem 0;
  flex-shrink: 0;
}
.chip {
  font-family: 'Outfit', sans-serif;
  font-size: 0.78rem;
  background: var(--card);
  border: 1px solid var(--border);
  color: var(--muted);
  padding: 0.35rem 0.85rem;
  border-radius: 999px;
  cursor: pointer;
  letter-spacing: 0.02em;
  transition: all 0.2s;
}
.chip:hover { border-color: var(--gold); color: var(--gold2); }

/* ── Chat messages ── */
.chat-area { flex: 1; overflow-y: auto; padding: 0.5rem 0 1rem; }

.msg-row { display: flex; margin: 0.6rem 0; gap: 0.6rem; align-items: flex-start; }
.msg-row.user  { flex-direction: row-reverse; }

.avatar {
  width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.95rem;
}
.avatar.bot  { background: linear-gradient(135deg, var(--gold), var(--red)); }
.avatar.user { background: var(--card); border: 1px solid var(--border); }

.bubble {
  font-family: 'Outfit', sans-serif;
  font-size: 0.93rem;
  line-height: 1.6;
  padding: 0.7rem 1rem;
  border-radius: 4px 16px 16px 16px;
  max-width: 75%;
}
.bubble.bot {
  background: var(--card);
  border: 1px solid var(--border);
  color: var(--cream);
  border-radius: 4px 16px 16px 16px;
}
.bubble.user {
  background: var(--gold);
  color: #0e0c0a;
  font-weight: 500;
  border-radius: 16px 4px 16px 16px;
}

/* ── Kolam image card ── */
.kolam-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1rem;
  margin-top: 0.5rem;
  max-width: 520px;
}
.kolam-card-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: 1rem;
  color: var(--gold);
  font-style: italic;
  margin-bottom: 0.6rem;
}
.kolam-card img { width: 100%; border-radius: 8px; display: block; }

/* ── Input bar ── */
.input-bar {
  flex-shrink: 0;
  padding: 0.75rem 0 1rem;
  border-top: 1px solid var(--border);
}

/* Streamlit widget overrides */
div[data-baseweb="input"] > div {
  background: var(--card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}
div[data-baseweb="input"] input {
  background: transparent !important;
  color: var(--cream) !important;
  font-family: 'Outfit', sans-serif !important;
  font-size: 0.93rem !important;
}
div[data-baseweb="input"] input::placeholder { color: var(--muted) !important; }
div[data-baseweb="input"] input:focus { box-shadow: none !important; }
div[data-baseweb="input"]:focus-within { border-color: var(--gold) !important; }

.stButton > button {
  background: var(--gold) !important;
  color: #0e0c0a !important;
  border: none !important;
  border-radius: 10px !important;
  font-family: 'Outfit', sans-serif !important;
  font-weight: 500 !important;
  padding: 0.55rem 1.5rem !important;
  font-size: 0.9rem !important;
  transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.82 !important; }

.stDownloadButton > button {
  background: transparent !important;
  border: 1px solid var(--border) !important;
  color: var(--muted) !important;
  font-size: 0.78rem !important;
  border-radius: 8px !important;
  padding: 0.28rem 0.75rem !important;
  font-family: 'Outfit', sans-serif !important;
}
.stDownloadButton > button:hover {
  border-color: var(--gold) !important;
  color: var(--gold2) !important;
}

/* ── Spinner ── */
.thinking {
  font-family: 'Outfit', sans-serif;
  font-size: 0.85rem;
  color: var(--muted);
  padding: 0.5rem 0;
  font-style: italic;
  letter-spacing: 0.04em;
}
.dot-anim::after {
  content: '';
  animation: dots 1.4s steps(4, end) infinite;
}
@keyframes dots {
  0%,20%  { content: '.'; }
  40%     { content: '..'; }
  60%     { content: '...'; }
  80%,100%{ content: ''; }
}

/* Scrollbar */
.chat-area::-webkit-scrollbar { width: 4px; }
.chat-area::-webkit-scrollbar-track { background: transparent; }
.chat-area::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

/* Key setup banner */
.setup-banner {
  font-family: 'Outfit', sans-serif;
  background: #2a1a0a;
  border: 1px solid var(--gold);
  border-radius: 10px;
  padding: 0.8rem 1rem;
  font-size: 0.85rem;
  color: var(--gold2);
  margin-bottom: 0.75rem;
  line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# ── Gemini helpers ────────────────────────────────────────────────────────────
def get_api_key():
    return st.session_state.get("api_key", "") or st.secrets.get("GEMINI_API_KEY", "")


def generate_kolam_image(prompt: str, api_key: str) -> bytes | None:
    """
    Use Gemini Imagen (gemini-2.0-flash-preview-image-generation)
    to generate a kolam image from the user prompt.
    Returns PNG bytes or None on failure.
    """
    try:
        client = genai2.Client(api_key=api_key)

        enhanced = (
            f"Create a traditional South Indian Kolam (Rangoli) design: {prompt}. "
            "The kolam should have: symmetrical patterns, dots connected by flowing curves, "
            "traditional geometric style, clean black lines on white background, "
            "authentic South Indian kolam art style."
        )

        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=enhanced,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            ),
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                return part.inline_data.data   # raw bytes

        return None

    except Exception as e:
        st.session_state["last_error"] = str(e)
        return None


def chat_response(prompt: str, api_key: str) -> str:
    """Get a short friendly text response from Gemini about the kolam."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        system = (
            "You are Kolam AI, a friendly assistant specialising in South Indian kolam art. "
            "When a user asks to generate a kolam, give ONE short encouraging sentence "
            "(max 20 words) then stop. Be warm and culturally respectful."
        )
        r = model.generate_content(f"{system}\n\nUser: {prompt}")
        return r.text.strip()
    except Exception:
        return "✨ Generating your kolam design now…"


# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "api_key" not in st.session_state:
    st.session_state.api_key = ""


# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="site-header">
  <h1>🪔 Kolam AI</h1>
</div>
""", unsafe_allow_html=True)


# ── API KEY input (sidebar-style inline) ─────────────────────────────────────
api_key = get_api_key()
if not api_key:
    st.markdown("""
    <div class="setup-banner">
      🔑 Enter your <b>Gemini API key</b> below to start generating kolam designs.<br>
      Get a free key at <b>aistudio.google.com</b>
    </div>
    """, unsafe_allow_html=True)
    col_k, col_b = st.columns([4, 1])
    with col_k:
        entered = st.text_input("Gemini API Key", type="password",
                                placeholder="AIza...",
                                label_visibility="collapsed")
    with col_b:
        if st.button("Save Key"):
            st.session_state.api_key = entered
            st.rerun()
    st.stop()


# ── Suggestion chips ──────────────────────────────────────────────────────────
SUGGESTIONS = [
    "Draw a 4×4 curved kolam",
    "Create a 5×5 traditional kolam",
    "Generate a lotus kolam",
    "Make a Pongal kolam design",
    "Draw a peacock kolam",
    "Create a star kolam pattern",
]

st.markdown('<div class="chips">' +
    "".join(f'<span class="chip">{s}</span>' for s in SUGGESTIONS) +
    '</div>', unsafe_allow_html=True)


# ── Render chat history ───────────────────────────────────────────────────────
st.markdown('<div class="chat-area">', unsafe_allow_html=True)

for msg in st.session_state.messages:
    role = msg["role"]

    if role == "user":
        st.markdown(f"""
        <div class="msg-row user">
          <div class="avatar user">🙏</div>
          <div class="bubble user">{msg["content"]}</div>
        </div>""", unsafe_allow_html=True)

    elif role == "assistant":
        st.markdown(f"""
        <div class="msg-row">
          <div class="avatar bot">🪔</div>
          <div class="bubble bot">{msg["content"]}</div>
        </div>""", unsafe_allow_html=True)

        # Show image if stored
        if "image_b64" in msg:
            img_bytes = base64.b64decode(msg["image_b64"])
            st.markdown('<div class="kolam-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="kolam-card-title">{msg.get("title","Kolam Design")}</div>',
                        unsafe_allow_html=True)
            st.image(img_bytes, use_container_width=True)

            dl1, dl2, _ = st.columns([1, 1, 3])
            with dl1:
                st.download_button("⬇ PNG", data=img_bytes,
                                   file_name="kolam.png", mime="image/png",
                                   key=f"png_{msg['id']}")
            st.markdown('</div>', unsafe_allow_html=True)

        elif "error" in msg:
            st.markdown(f'<div style="color:#c45a3a;font-size:0.82rem;'
                        f'padding:0.4rem 0;font-family:Outfit,sans-serif">'
                        f'⚠ {msg["error"]}</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)


# ── Input bar ─────────────────────────────────────────────────────────────────
st.markdown('<div class="input-bar">', unsafe_allow_html=True)

with st.form("chat_form", clear_on_submit=True):
    col_i, col_b2 = st.columns([5, 1])
    with col_i:
        user_input = st.text_input(
            "", placeholder='e.g. "Draw a 5×5 curved kolam with lotus centre"',
            label_visibility="collapsed"
        )
    with col_b2:
        send = st.form_submit_button("Send ✦")

st.markdown('</div>', unsafe_allow_html=True)


# ── Handle send ───────────────────────────────────────────────────────────────
if send and user_input.strip():
    prompt = user_input.strip()
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.spinner("🪔 Kolam AI is drawing your design…"):
        # 1. Text reply
        text_reply = chat_response(prompt, get_api_key())

        # 2. Image generation
        img_bytes = generate_kolam_image(prompt, get_api_key())

    msg_id = len(st.session_state.messages)

    if img_bytes:
        b64 = base64.b64encode(img_bytes).decode()
        st.session_state.messages.append({
            "role": "assistant",
            "content": text_reply,
            "image_b64": b64,
            "title": f"Kolam — {prompt[:50]}",
            "id": msg_id,
        })
    else:
        err = st.session_state.pop("last_error", "Image generation failed.")
        st.session_state.messages.append({
            "role": "assistant",
            "content": text_reply,
            "error": f"Could not generate image. {err}",
            "id": msg_id,
        })

    st.rerun()