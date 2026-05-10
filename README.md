# 🔬 Scholar Lens

> AI-Powered Research Paper Assistant — Extract, Summarize, and Chat with your academic papers.

Scholar Lens is a Streamlit-based application that leverages Groq's blazing-fast LLMs to help researchers and students digest academic papers efficiently. Upload a PDF, and the app automatically extracts sections, generates structured summaries with key points, builds a RAG-based knowledge base, and lets you chat with your paper.

---

## ✨ Features

- **📤 Smart PDF Upload** — Extracts text and auto-detects paper structure (Abstract, Introduction, Methodology, etc.)
- **📄 Full Paper View** — Browse extracted content by section or as continuous text
- **📝 Section-wise Summarization** — AI-generated summaries and key points for every detected section
- **💬 RAG Chat** — Ask questions about methodology, results, or definitions using Retrieval-Augmented Generation
- **🎨 Clean UI** — Beautiful, theme-aware interface with excellent readability
- **⚡ Fast Inference** — Powered by Groq API for low-latency LLM responses

---

## 🚀 Demo

```bash
streamlit run app.py
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | [Streamlit](https://streamlit.io/) |
| **LLM** | [Groq](https://groq.com/) (Llama 3 / GPT-OSS via OpenAI-compatible API) |
| **PDF Parsing** | [PyMuPDF](https://pymupdf.readthedocs.io/) |
| **Embeddings** | [HuggingFace](https://huggingface.co/) (`sentence-transformers/all-MiniLM-L6-v2`) |
| **Vector Store** | [FAISS](https://github.com/facebookresearch/faiss) |
| **Orchestration** | [LangChain](https://www.langchain.com/) |
| **Structured Output** | [Pydantic](https://docs.pydantic.dev/) |

---

## 📁 Project Structure

```
scholar_lens/
├── app.py              # Streamlit UI & page routing
├── core.py             # PDF extraction, summarization, RAG pipeline
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/scholar-lens.git
cd scholar-lens
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your Groq API Key

Get your free API key from [console.groq.com](https://console.groq.com/keys).

The app will prompt you to enter the key on first launch. No `.env` file is required, but you can optionally create one:

```bash
# .env (optional)
GROQ_API_KEY=gsk_your_key_here
```

---

## 🖥️ Usage

```bash
streamlit run app.py
```

1. **Enter your Groq API Key** on the welcome screen
2. **Upload a PDF** research paper on the Home page
3. Click **⚡ Process Paper** — the app will:
   - Extract and detect sections
   - Summarize each section with AI
   - Build a RAG knowledge base
4. Navigate via the sidebar:
   - **📄 Full Paper** — read the extracted text
   - **📝 Summarized Sections** — view summaries & key points
   - **💬 Chat** — ask paper-specific questions

---

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Your Groq API key (starts with `gsk_`) | ✅ Yes |

---

## 🧠 How It Works

### 1. PDF Extraction (`core.py`)
- Parses PDFs using **PyMuPDF**
- Auto-detects heading styles (ALL CAPS vs Title Case)
- Splits content into sections (Abstract, 1. Introduction, 2. Methodology, etc.)
- Automatically excludes **References** / **Bibliography** from sections

### 2. Summarization
- Uses **LangChain Agents** with **Pydantic** structured output
- Generates per-section:
  - `summary`: Concise overview
  - `key_points`: List of actionable takeaways
- Powered by Groq's `openai/gpt-oss-120b` model

### 3. RAG Pipeline
- Documents chunked with **RecursiveCharacterTextSplitter**
- Embedded via **HuggingFace** `all-MiniLM-L6-v2`
- Stored in **FAISS** vector store
- **RetrievalQA** chain answers user queries with cited context

---

## 📝 Requirements

```text
streamlit
pymupdf
langchain
langchain-groq
langchain-community
langchain-text-splitters
langchain-huggingface
faiss-cpu
pydantic
sentence-transformers
python-dotenv
torchvision
```

> **Note:** `torchvision` is included to suppress optional dependency warnings from `sentence-transformers`.

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgements

- [Groq](https://groq.com/) for ultra-fast LLM inference
- [LangChain](https://www.langchain.com/) for the amazing LLM framework
- [Streamlit](https://streamlit.io/) for the beautiful Python UI framework

---

<p align="center">
  <b>Made with ❤️ for researchers and students everywhere.</b>
</p>
