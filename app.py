import streamlit as st
import requests
from pypdf import PdfReader

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="PDF Chatbot",
    page_icon="🤖",
    layout="wide"
)

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>

.main {
    background-color: #0e1117;
    color: white;
}

.stApp {
    background-color: #0e1117;
}

h1, h2, h3, p {
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #161b22;
}

.stChatMessage {
    border-radius: 10px;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)

# =========================
# API CONFIG
# =========================

OPENROUTER_API_KEY = st.secrets["OPENROUTER_API_KEY"]

OPENROUTER_API_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

MODEL_NAME = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"

# =========================
# SESSION STATES
# =========================

if "pdf_content" not in st.session_state:
    st.session_state.pdf_content = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# =========================
# FUNCTIONS
# =========================

def extract_pdf_text(pdf_file):
    try:
        pdf_reader = PdfReader(pdf_file)

        text = ""

        for page in pdf_reader.pages:
            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

        return text

    except Exception as e:
        st.error(f"PDF Error: {e}")
        return None


def check_api_status():

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            }
        ],
        "max_tokens": 10
    }

    try:
        response = requests.post(
            OPENROUTER_API_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=15
        )

        return response.status_code == 200

    except:
        return False


def chat_with_pdf(user_message):

    pdf_context = st.session_state.pdf_content[:15000]

    system_prompt = f"""
You are a helpful PDF assistant.

Answer questions only from the PDF content below.

PDF CONTENT:
{pdf_context}
"""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1000
    }

    try:
        response = requests.post(
            OPENROUTER_API_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=60
        )

        if response.status_code == 200:
            result = response.json()

            return result["choices"][0]["message"]["content"]

        return f"API Error: {response.status_code}"

    except Exception as e:
        return f"Error: {e}"


# =========================
# SIDEBAR
# =========================

with st.sidebar:

    st.title("⚙️ PDF Chatbot")

    api_ok = check_api_status()

    if api_ok:
        st.success("API Connected")
    else:
        st.error("API Failed")

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"]
    )

    if uploaded_file:

        with st.spinner("Reading PDF..."):

            text = extract_pdf_text(uploaded_file)

            if text:
                st.session_state.pdf_content = text
                st.success("PDF Loaded Successfully")


# =========================
# MAIN UI
# =========================

st.title("🤖 PDF Chatbot")

st.write("Upload a PDF and chat with it.")

# Display chat history

for role, message in st.session_state.chat_history:

    with st.chat_message(role):
        st.markdown(message)

# Chat input

user_input = st.chat_input("Ask something about the PDF...")

if user_input:

    if not st.session_state.pdf_content:
        st.warning("Please upload a PDF first.")

    else:

        st.session_state.chat_history.append(("user", user_input))

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                response = chat_with_pdf(user_input)

                st.markdown(response)

        st.session_state.chat_history.append(("assistant", response))