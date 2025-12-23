import streamlit as st
from pdf_utils import extract_text_by_page, extract_ocr
from excel_utils import extract_excel_text
from chunking import chunk_pages
from gemini_client import ask_gemini_stream


# ---------------- MEMORY ----------------
def get_conversation_memory(chat_history, max_turns=4):
    recent = chat_history[-(max_turns * 2):]
    return "\n".join(f"{r.capitalize()}: {m}" for r, m in recent)


# ---------------- CONFIG ----------------
st.set_page_config(page_title="AI Document Assistant", layout="wide")
st.title("📄 AI Document Assistant (PDF + Excel)")

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("ℹ️ App Info")
    st.markdown("**Supported Files:** PDF, Excel")
    st.markdown("**Model:** Gemini 2.5 Flash")

    if st.button("🧹 Clear Chat"):
        st.session_state.chat_history = []

    if st.button("📂 Reset File"):
        st.session_state.pages = []
        st.session_state.auto_summary = ""


# ---------------- SESSION STATE ----------------
if "pages" not in st.session_state:
    st.session_state.pages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "auto_summary" not in st.session_state:
    st.session_state.auto_summary = ""


# ---------------- FILE UPLOAD ----------------
uploaded_file = st.file_uploader(
    "📤 Upload PDF or Excel",
    type=["pdf", "xlsx", "xls"]
)

if uploaded_file:
    file_name = uploaded_file.name.lower()

    with st.spinner("🔍 Processing file..."):
        # ---------- PDF ----------
        if file_name.endswith(".pdf"):
            pdf_bytes = uploaded_file.read()
            pages = extract_text_by_page(pdf_bytes)

            ocr_pages = extract_ocr(pdf_bytes)
            for ocr in ocr_pages:
                for page in pages:
                    if page["page"] == ocr["page"]:
                        page["text"] += "\n[OCR TEXT]\n" + ocr["text"]

        # ---------- EXCEL ----------
        else:
            pages = extract_excel_text(uploaded_file)

        st.session_state.pages = pages

    st.success(f"✅ File Loaded ({len(pages)} sections)")


# ---------------- AUTO SUMMARY ----------------
if st.session_state.pages and not st.session_state.auto_summary:
    chunks = chunk_pages(st.session_state.pages, chunk_size=2500)

    with st.spinner("🧠 Generating summary..."):
        summary = ""
        for chunk in chunks[:2]:
            prompt = f"""
You are a helpful assistant.

Create a clear summary of the document.

Guidelines:
- Identify document type
- Use headings
- Use bullet points
- Keep it concise

DOCUMENT CONTENT:
{chunk['text']}
"""
            for token in ask_gemini_stream(prompt):
                summary += token

        st.session_state.auto_summary = summary.strip()


if st.session_state.auto_summary:
    st.subheader("📌 Document Summary")
    st.markdown(st.session_state.auto_summary)


# ---------------- CHAT ----------------
st.subheader("💬 Ask questions about the document")
question = st.chat_input("Ask anything about the file...")

if question and st.session_state.pages:
    st.session_state.chat_history.append(("user", question))
    memory = get_conversation_memory(st.session_state.chat_history)

    chunks = chunk_pages(st.session_state.pages)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        answer = ""

        for chunk in chunks:
            prompt = f"""
You are a helpful and conversational AI assistant.

Conversation:
{memory}

Use the document below as your main reference.
Explain clearly with headings and bullet points.

DOCUMENT CONTENT:
{chunk['text']}

QUESTION:
{question}
"""
            for token in ask_gemini_stream(prompt):
                answer += token
                placeholder.markdown(answer)

        if not answer.strip():
            answer = "I couldn’t find enough information in the document."

    st.session_state.chat_history.append(("assistant", answer))


# ---------------- CHAT HISTORY ----------------
for role, msg in st.session_state.chat_history:
    with st.chat_message(role):
        st.write(msg)
