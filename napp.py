import streamlit as st
import os
import time
from core import extract_sections, summarize_sections, build_rag

st.set_page_config(
    page_title="Scholar Lens",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── THEME-AWARE CSS ───
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    .paper-text {
        font-family: Georgia, 'Times New Roman', serif;
        font-size: 1.15rem;
        line-height: 1.85;
    }

    .summary-block {
        font-family: Georgia, 'Times New Roman', serif;
        font-size: 1.1rem;
        line-height: 1.75;
        border-left: 3px solid #6366f1;
        padding: 0.75rem 1rem;
        margin: 0.75rem 0 1.25rem 0;
        background-color: rgba(99, 102, 241, 0.06);
        border-radius: 0 8px 8px 0;
    }

    .kp-tag {
        display: inline-block;
        background-color: rgba(128, 128, 128, 0.12);
        border: 1px solid rgba(128, 128, 128, 0.22);
        padding: 0.35rem 0.85rem;
        border-radius: 8px;
        margin: 0.2rem 0.3rem 0.2rem 0;
        font-size: 0.95rem;
        color: inherit;
        line-height: 1.4;
    }

    .chat-user {
        background-color: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.22);
        border-radius: 14px 14px 4px 14px;
        padding: 1rem;
        margin: 0.4rem 0;
    }
    .chat-bot {
        background-color: rgba(147, 51, 234, 0.08);
        border: 1px solid rgba(147, 51, 234, 0.18);
        border-radius: 14px 14px 14px 4px;
        padding: 1rem;
        margin: 0.4rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ───
defaults = {
    "api_key": None,
    "processed": False,
    "sections_display": {},
    "summaries": {},
    "qa_chain": None,
    "chat_history": [],
    "temp_path": None
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── API KEY GATE ───
if not st.session_state.api_key:
    left, center, right = st.columns([1, 2, 1])
    with center:
        st.title("🔬 Scholar Lens")
        st.markdown("AI-Powered Research Paper Assistant")
        with st.container(border=True):
            st.markdown("### Welcome")
            st.write("Upload a research paper, get section-wise summaries, key points, and RAG-based Q&A — all powered by Groq.")
            key_input = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
            if st.button("🚀 Launch App", use_container_width=True, type="primary"):
                if key_input and key_input.startswith("gsk_"):
                    st.session_state.api_key = key_input
                    os.environ["GROQ_API_KEY"] = key_input
                    st.success("Key accepted! Launching...")
                    time.sleep(0.8)
                    st.rerun()
                else:
                    st.error("Please enter a valid Groq API key starting with 'gsk_'")
    st.stop()

os.environ["GROQ_API_KEY"] = st.session_state.api_key

# ─── SIDEBAR ───
with st.sidebar:
    st.markdown("## 🔬 Scholar Lens")
    st.markdown("---")
    page = st.radio(
        "Menu",
        ["🏠 Home", "📄 Full Paper", "📝 Summarized Sections", "💬 Chat"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    if st.button("🚪 Reset API Key", use_container_width=True):
        if st.session_state.temp_path and os.path.exists(st.session_state.temp_path):
            os.unlink(st.session_state.temp_path)
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
    st.markdown("<div style='margin-top:6rem; font-size:0.75rem; opacity:0.5;'>Scholar Lens v1.0</div>", unsafe_allow_html=True)

# ─── HOME ───
if page == "🏠 Home":
    st.title("🏠 Home")
    st.markdown("Upload your research paper to begin")

    c1, c2 = st.columns([2, 1])

    with c1:
        with st.container(border=True):
            st.markdown("### 📤 Upload Paper")
            uploaded = st.file_uploader("Choose a PDF file", type=["pdf"], label_visibility="collapsed")

            if uploaded:
                st.success(f"Selected: **{uploaded.name}**")

                if st.session_state.temp_path and os.path.exists(st.session_state.temp_path):
                    os.unlink(st.session_state.temp_path)
                    st.session_state.temp_path = None

                if st.button("⚡ Process Paper", type="primary", use_container_width=True):
                    with st.status("⏳ Processing your paper... Please wait", expanded=True) as status:
                        st.write("📖 Extracting text and identifying sections...")
                        text_orig, sections, sections_display, path = extract_sections(uploaded.getvalue())
                        st.session_state.temp_path = path
                        st.session_state.sections_display = sections_display

                        st.write(f"✅ Found **{len(sections)}** sections. Starting summarization...")

                        # ─── SECTION-BY-SECTION SUMMARIZATION WITH PROGRESS BAR ───
                        summaries = {}
                        total_sections = len(sections)
                        progress_bar = st.progress(0.0, text="Summarizing sections...")

                        for idx, (key, value) in enumerate(sections.items()):
                            progress_text = f"Summarizing section {idx + 1} of {total_sections}: {key}"
                            progress_bar.progress(idx / total_sections, text=progress_text)

                            # Summarize single section
                            from langchain_groq import ChatGroq
                            from langchain.agents import create_agent
                            from core import Section

                            model = ChatGroq(model="openai/gpt-oss-120b", api_key=st.session_state.api_key)
                            agent = create_agent(model=model, response_format=Section)
                            response = agent.invoke({
                                "messages": [
                                    {"role": "system", "content": "You are a helpful assistant that summarizes research articles and gives key points."},
                                    {"role": "user", "content": value}
                                ]
                            })
                            summaries[key] = response
                            time.sleep(15)

                        progress_bar.progress(1.0, text="Summarization complete!")
                        time.sleep(0.5)
                        progress_bar.empty()

                        st.session_state.summaries = summaries

                        st.write("🧠 Building RAG knowledge base...")
                        _, qa_chain = build_rag(path, st.session_state.api_key)
                        st.session_state.qa_chain = qa_chain

                        st.session_state.processed = True
                        status.update(label="✅ All tasks complete! Explore the sidebar.", state="complete")
                        time.sleep(1.2)
                        st.rerun()

    with c2:
        with st.container(border=True):
            st.markdown("### ✨ What You Get")
            st.markdown("""
            - **📄 Full Paper** — Original extracted text with sections
            - **📝 Summarized Sections** — AI summaries & key points per section
            - **💬 Chat** — RAG-based Q&A on your paper
            """)
            if st.session_state.processed:
                st.divider()
                st.success("Paper loaded successfully!")
                st.metric("Sections Detected", len(st.session_state.sections_display))

# ─── FULL PAPER ───
elif page == "📄 Full Paper":
    st.title("📄 Full Paper")

    if not st.session_state.processed:
        st.warning("Please upload and process a paper from **Home** first.")
    else:
        tab1, tab2 = st.tabs(["📑 By Section", "📝 Continuous Text"])

        with tab1:
            for sec_name, content in st.session_state.sections_display.items():
                with st.expander(sec_name):
                    st.markdown(f'<div class="paper-text">{content}</div>', unsafe_allow_html=True)

        with tab2:
            full_text = "\n\n".join([f"**{k}**\n\n{v}" for k, v in st.session_state.sections_display.items()])
            st.markdown(f'<div class="paper-text">{full_text}</div>', unsafe_allow_html=True)

# ─── SUMMARIZED SECTIONS ───
elif page == "📝 Summarized Sections":
    st.title("📝 Summarized Sections")
    st.markdown("AI-generated summaries and key takeaways")

    if not st.session_state.processed:
        st.warning("Please upload and process a paper from **Home** first.")
    else:
        for sec_name, response in st.session_state.summaries.items():
            with st.container(border=True):
                # Capitalize / sentence-case the section heading
                display_name = sec_name.upper()
                st.subheader(f"📌 {display_name}")

                structured = response.get("structured_response", response)

                if hasattr(structured, "summary"):
                    st.markdown("**Summary**")
                    st.markdown(f'<div class="summary-block">{structured.summary}</div>', unsafe_allow_html=True)

                if hasattr(structured, "key_points"):
                    st.markdown("**Key Points**")
                    tags_html = "".join([f'<span class="kp-tag">✦ {pt}</span>' for pt in structured.key_points])
                    st.markdown(f'<div>{tags_html}</div>', unsafe_allow_html=True)

# ─── CHAT ───
elif page == "💬 Chat":
    st.title("💬 Chat with Paper")
    st.markdown("Ask anything about the uploaded research")

    if not st.session_state.processed:
        st.warning("Please upload and process a paper from **Home** first.")
    else:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                with st.chat_message("user"):
                    st.markdown(f'<div class="chat-user">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                with st.chat_message("assistant"):
                    st.markdown(f'<div class="chat-bot">{msg["content"]}</div>', unsafe_allow_html=True)

        if query := st.chat_input("Ask about methodology, results, definitions..."):
            st.session_state.chat_history.append({"role": "user", "content": query})
            with st.chat_message("user"):
                st.markdown(f'<div class="chat-user">{query}</div>', unsafe_allow_html=True)

            with st.chat_message("assistant"), st.spinner("Retrieving context..."):
                try:
                    result = st.session_state.qa_chain.invoke({"query": query})
                    answer = result["result"]
                except Exception as e:
                    answer = f"❌ Error: {e}"

                # Render answer with markdown for proper formatting (LaTeX, bold, etc.)
                with st.chat_message("assistant"):
                    st.markdown(answer)
                st.session_state.chat_history.append({"role": "assistant", "content": answer})