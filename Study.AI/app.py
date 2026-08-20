import uuid
import re
import ollama
import streamlit as st

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="StudyBuddy 1.0",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Under the hood local engine string
MODEL_ENGINE = "deepseek-r1:1.5b"

# --- CHATGPT DARK THEME CSS ---
st.markdown("""
<style>
    /* ChatGPT Core Palette */
    .stApp {
        background-color: #202123 !important;
        color: #ECECF1 !important;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
    }

    header[data-testid="stHeader"] { background-color: transparent !important; }
    div[data-testid="stToolbar"] { visibility: hidden; }

    /* Custom Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #202123; }
    ::-webkit-scrollbar-thumb { background: #424242; border-radius: 3px; }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #262626 !important;
        border-right: 1px solid #383838 !important;
    }

    /* Primary Action Button (New Chat) */
    div[data-testid="stSidebar"] .stButton>button {
        background-color: transparent !important;
        color: #ECECF1 !important;
        border: 1px solid #424242 !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        padding: 10px 14px !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stSidebar"] .stButton>button:hover {
        background-color: #2F2F2F !important;
        border-color: #565656 !important;
    }

    /* 2D CLOUD HEADER DESIGN */
    .cloud-header-wrapper {
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 24px;
        padding: 10px 0;
    }

    .cloud-card {
        position: relative;
        background: #2F2F2F;
        border: 1px solid #424242;
        border-radius: 24px;
        padding: 12px 32px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }

    .cloud-card::before {
        content: '';
        position: absolute;
        top: -10px;
        left: 20px;
        width: 20px;
        height: 20px;
        background: #2F2F2F;
        border-top: 1px solid #424242;
        border-left: 1px solid #424242;
        border-radius: 50%;
    }

    .cloud-card::after {
        content: '';
        position: absolute;
        top: -12px;
        right: 24px;
        width: 24px;
        height: 24px;
        background: #2F2F2F;
        border-top: 1px solid #424242;
        border-right: 1px solid #424242;
        border-radius: 50%;
    }

    .cloud-title {
        font-size: 20px;
        font-weight: 600;
        color: #FFFFFF;
        letter-spacing: 0.2px;
        margin: 0;
    }

    /* Hero Welcome Screen */
    .hero-container {
        text-align: center;
        padding: 30px 20px 20px 20px;
    }
    .hero-title {
        font-size: 32px;
        font-weight: 600;
        color: #FFFFFF;
        margin-bottom: 8px;
    }
    .hero-subtitle {
        color: #B4B4B4;
        font-size: 15px;
        margin-bottom: 20px;
    }

    /* CENTERED CHATGPT INPUT OVERRIDES */
    div[data-testid="stBottom"] {
        position: relative !important;
        bottom: auto !important;
        background-color: transparent !important;
        padding-top: 10px !important;
    }
    
    div[data-testid="stChatInput"] {
        max-width: 760px !important;
        margin: 0 auto !important;
        border-radius: 24px !important;
        border: 1px solid #424242 !important;
        background-color: #2F2F2F !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
        padding: 4px !important;
    }
    div[data-testid="stChatInput"]:focus-within {
        border-color: #565656 !important;
    }
    div[data-testid="stChatInput"] > div {
        border: none !important;
        background-color: transparent !important;
        box-shadow: none !important;
    }
    div[data-testid="stChatInput"] [data-baseweb="input"],
    div[data-testid="stChatInput"] [data-baseweb="base-input"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    div[data-testid="stChatInput"] textarea {
        color: #ECECF1 !important;
        font-size: 15px !important;
        background: transparent !important;
    }

    /* Chat Messages styling */
    div[data-testid="stChatMessage"] {
        background-color: transparent !important;
        padding: 16px 0 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION INITIALIZATION ---
if "chats" not in st.session_state:
    st.session_state.chats = {}
if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

def create_new_chat():
    chat_id = str(uuid.uuid4())[:8]
    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }
    st.session_state.active_chat_id = chat_id
    return chat_id

if not st.session_state.active_chat_id:
    create_new_chat()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("<h3 style='color: #FFFFFF; margin-bottom: 20px; font-weight: 600;'>ChatGPT</h3>", unsafe_allow_html=True)
    if st.button("➕  New Chat", use_container_width=True):
        create_new_chat()
        st.rerun()

    st.markdown("<br><p style='font-size: 11px; color: #8E8EA0; font-weight: 600; letter-spacing: 0.5px;'>REVIEWS & HISTORY</p>", unsafe_allow_html=True)

    for cid, chat in list(st.session_state.chats.items()):
        col_chat, col_del = st.columns([0.82, 0.18])
        chat_label = f"💬  {chat['title']}"

        if col_chat.button(chat_label, key=f"btn_{cid}", use_container_width=True):
            st.session_state.active_chat_id = cid
            st.rerun()

        if col_del.button("🗑️", key=f"del_{cid}"):
            del st.session_state.chats[cid]
            if st.session_state.active_chat_id == cid:
                st.session_state.active_chat_id = list(st.session_state.chats.keys())[0] if st.session_state.chats else create_new_chat()
            st.rerun()

# --- HEADER BAR ---
st.markdown("""
<div class="cloud-header-wrapper">
    <div class="cloud-card">
        <span style="font-size: 24px;">☁️</span>
        <span class="cloud-title">StudyBuddy 1.0</span>
    </div>
</div>
""", unsafe_allow_html=True)

current_chat = st.session_state.chats[st.session_state.active_chat_id]

# --- WELCOME SCREEN ---
if not current_chat["messages"]:
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">What can I help with today?</div>
        <div class="hero-subtitle">Ask questions, debug code, or brainstorm ideas together.</div>
    </div>
    """, unsafe_allow_html=True)

# --- RENDER CHAT HISTORY ---
for msg in current_chat["messages"]:
    avatar = "👤" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        clean_content = re.sub(r'<think>.*?</think>', '', msg["content"], flags=re.DOTALL).strip()
        st.markdown(clean_content)

# --- USER INPUT EXECUTION ---
prompt = None
if "prompt_trigger" in st.session_state and st.session_state.prompt_trigger:
    prompt = st.session_state.prompt_trigger
    st.session_state.prompt_trigger = None
else:
    prompt = st.chat_input("Message StudyBuddy 1.0...")

if prompt:
    if not current_chat["messages"]:
        current_chat["title"] = prompt[:20] + "..." if len(prompt) > 20 else prompt

    current_chat["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):
        messages_payload = [
            {"role": "system", "content": "You are StudyBuddy 1.0, an expert academic assistant powered by an LLM engine. Provide clean, concise markdown responses."}
        ]
        for m in current_chat["messages"][-6:]:
            messages_payload.append({"role": m["role"], "content": m["content"]})

        try:
            with st.spinner("Thinking..."):
                stream = ollama.chat(
                    model=MODEL_ENGINE,
                    messages=messages_payload,
                    stream=True,
                    options={"num_ctx": 2048}
                )

                def stream_response():
                    for chunk in stream:
                        yield chunk['message']['content']

                full_response = st.write_stream(stream_response())

            clean_response = re.sub(r'<think>.*?</think>', '', full_response, flags=re.DOTALL).strip()
            current_chat["messages"].append({"role": "assistant", "content": clean_response})

        except Exception as e:
            st.error(f"Error connecting to StudyBuddy 1.0: {e}")