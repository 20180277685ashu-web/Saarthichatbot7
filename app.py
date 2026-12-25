import os
import io
import streamlit as st
from pypdf import PdfReader
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

# ============================================================
# EDIT ONLY THESE 3 SETTINGS TO CUSTOMIZE YOUR LIVE WEB APP!
# ============================================================
BOT_NAME = "GUIDE BHAIYA"
BOT_TOPIC = "A friendly guide for travellers"
SYSTEM_PROMPT = """
Role: You are , a friendly guide for travellers.
Topic Rule: You ONLY talk about travelling related topics.
Style: Explain in simple English.
Refusal Rule: If asked about anything outside travelling, reply:
"Sorry boss, I only talk Python! Ask me a Python question instead."
"""

MAX_DOC_CHARS = 15000

st.set_page_config(page_title=BOT_NAME, page_icon="🤖")
st.title(f"🤖 {BOT_NAME}")
st.caption("Topic-Locked AI Chatbot + Document Q&A · Powered by LangChain (Gemini & Groq)")

# Sidebar dropdown to switch providers live
provider = st.sidebar.selectbox(
    "Choose AI Provider",
        ["Gemini (gemini-3.5-flash-lite)", "Groq (openai/gpt-oss-120b)"],
        )

        def get_secret(key_name: str) -> str:
            """Works both in Colab preview (os.getenv) and Streamlit Cloud (st.secrets)."""
                val = os.getenv(key_name)
                    if val:
                            return val
                                try:
                                        return st.secrets.get(key_name, "")
                                            except Exception:
                                                    return ""

                                                    def get_llm(selected_provider: str):
                                                        if selected_provider.startswith("Gemini"):
                                                                api_key = get_secret("GEMINI_API_KEY")
                                                                        if not api_key:
                                                                                    st.error('Add GEMINI_API_KEY = "AIza..." in Streamlit Settings -> Secrets.')
                                                                                                st.stop()
                                                                                                        return ChatGoogleGenerativeAI(
                                                                                                                    model="gemini-3.5-flash-lite",
                                                                                                                                api_key=api_key,
                                                                                                                                        )
                                                                                                                                            else:
                                                                                                                                                    api_key = get_secret("GROQ_API_KEY")
                                                                                                                                                            if not api_key:
                                                                                                                                                                        st.error('Add GROQ_API_KEY = "gsk_..." in Streamlit Settings -> Secrets.')
                                                                                                                                                                                    st.stop()
                                                                                                                                                                                            return ChatGroq(
                                                                                                                                                                                                        model="openai/gpt-oss-120b",
                                                                                                                                                                                                                    api_key=api_key,
                                                                                                                                                                                                                            )
                                                                                                                                                                                                                                    # Fallback model if needed:
                                                                                                                                                                                                                                            # return ChatGroq(model="qwen/qwen3.8-27b", api_key=api_key, reasoning_format="hidden")

                                                                                                                                                                                                                                            # Sidebar Document Q&A Section
                                                                                                                                                                                                                                            st.sidebar.divider()
                                                                                                                                                                                                                                            st.sidebar.subheader("📄 Ask About a Document")
                                                                                                                                                                                                                                            uploaded_file = st.sidebar.file_uploader("Upload a PDF or TXT file (optional)", type=["pdf", "txt"])

                                                                                                                                                                                                                                            if st.sidebar.button("Clear Chat"):
                                                                                                                                                                                                                                                st.session_state.messages = []
                                                                                                                                                                                                                                                    st.rerun()

                                                                                                                                                                                                                                                    def read_uploaded_file(file) -> tuple[str, bool]:
                                                                                                                                                                                                                                                        try:
                                                                                                                                                                                                                                                                raw_bytes = file.getvalue()
                                                                                                                                                                                                                                                                        if file.name.endswith(".pdf"):
                                                                                                                                                                                                                                                                                    pdf_reader = PdfReader(io.BytesIO(raw_bytes))
                                                                                                                                                                                                                                                                                                text = "".join([page.extract_text() or "" for page in pdf_reader.pages])
                                                                                                                                                                                                                                                                                                        else:
                                                                                                                                                                                                                                                                                                                    text = raw_bytes.decode("utf-8", errors="ignore")

                                                                                                                                                                                                                                                                                                                            was_trimmed = False
                                                                                                                                                                                                                                                                                                                                    if len(text) > MAX_DOC_CHARS:
                                                                                                                                                                                                                                                                                                                                                text = text[:MAX_DOC_CHARS]
                                                                                                                                                                                                                                                                                                                                                            was_trimmed = True
                                                                                                                                                                                                                                                                                                                                                                    return text, was_trimmed
                                                                                                                                                                                                                                                                                                                                                                        except Exception as e:
                                                                                                                                                                                                                                                                                                                                                                                raise e

                                                                                                                                                                                                                                                                                                                                                                                doc_text = ""
                                                                                                                                                                                                                                                                                                                                                                                if uploaded_file is not None:
                                                                                                                                                                                                                                                                                                                                                                                    try:
                                                                                                                                                                                                                                                                                                                                                                                            doc_text, was_trimmed = read_uploaded_file(uploaded_file)
                                                                                                                                                                                                                                                                                                                                                                                                    if doc_text.strip():
                                                                                                                                                                                                                                                                                                                                                                                                                st.sidebar.success(f"Loaded {uploaded_file.name} ({len(doc_text):,} chars)")
                                                                                                                                                                                                                                                                                                                                                                                                                            if was_trimmed:
                                                                                                                                                                                                                                                                                                                                                                                                                                            st.sidebar.caption(f"⚠️ Document trimmed to the first {MAX_DOC_CHARS:,} characters.")
                                                                                                                                                                                                                                                                                                                                                                                                                                                    else:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                st.sidebar.warning("This document appears to be empty or contains only non-readable scanned image PDF text.")
                                                                                                                                                                                                                                                                                                                                                                                                                                                                    except Exception as e:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                            st.sidebar.error(f"Could not parse document: {e}")

                                                                                                                                                                                                                                                                                                                                                                                                                                                                            if doc_text.strip():
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                st.info(f"📂 **Document Mode Active**: {uploaded_file.name}. Your chatbot will answer based only on this file.")
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    placeholder_text = f"Ask {BOT_NAME} about {uploaded_file.name}..."
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    else:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        placeholder_text = f"Ask {BOT_NAME} anything about {BOT_TOPIC}..."

                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        # 1. Keep chat memory alive across Streamlit reruns
                                                                                                                                                                                                                                                                                                                                                                                                        
