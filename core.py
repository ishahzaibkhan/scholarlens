# core.py
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from typing import List
from langchain.agents import create_agent
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import RetrievalQA
from dotenv import load_dotenv

import time
import pymupdf
import re
import tempfile
import os

load_dotenv()


# ─── PYDANTIC MODEL (Your exact code) ───
class Section(BaseModel):
    summary: str = Field(
        ..., description="A concise summary of the main ideas presented in the text.")
    key_points: List[str] = Field(
        ..., description="A list of the key points or takeaways from the text.")


# ─── HEADING EXTRACTION HELPERS ───
def detect_style(lines):
    for i, line in enumerate(lines):
        stripped = line.strip()
        next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if re.match(r'^\d+\.$', stripped) and next_line.isupper():
            return "allcaps"
        if re.match(r'^\d+\s+[A-Z][a-z]', stripped):
            return "titlecase"
    return "titlecase"


def extract_headings(lines, style):
    filtered_matches = ["abstract\n"]
    counter = 1

    for i, line in enumerate(lines):
        stripped = line.strip()
        next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""

        if style == "allcaps":
            if re.match(rf'^{counter}\.$', stripped) and next_line.isupper():
                heading = stripped + "\n" + next_line + "\n"
                filtered_matches.append(heading)
                counter += 1

        elif style == "titlecase":
            combined = stripped + " " + next_line
            if re.match(rf'^{counter}\s+[A-Z][a-z]', combined):
                heading = stripped + "\n" + next_line + "\n"
                filtered_matches.append(heading)
                counter += 1

    return filtered_matches


# ─── TEXT PIPELINE ───
def extract_sections(pdf_bytes: bytes):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(pdf_bytes)
        path = tmp.name

    doc = pymupdf.open(path)
    text_orig = ""
    for page in doc:
        text_orig += page.get_text()

    lines = text_orig.split("\n")
    style = detect_style(lines)
    filtered_matches = extract_headings(lines, style)

    # references/bibliography as cutoff only, not included in sections
    text_lower = text_orig.lower()
    cutoff = len(text_lower)
    for pat in [r'\breferences\b', r'\bbibliography\b']:
        ref_match = re.search(pat, text_lower)
        if ref_match:
            cutoff = ref_match.start()
            break

    sections_lower = {}
    sections_display = {}

    for i in range(len(filtered_matches)):
        start = text_lower.find(filtered_matches[i].lower())
        end = text_lower.find(filtered_matches[i + 1].lower()) if i + 1 < len(filtered_matches) else cutoff

        if end <= start:
            end = cutoff

        section_name = re.sub(r'\s+', ' ', filtered_matches[i]).strip()

        # skip references/bibliography section if detected as heading
        if re.search(r'\b(references|bibliography)\b', section_name, re.IGNORECASE):
            continue

        section_content_lower = re.sub(r'\s+', ' ', text_lower[start:end]).strip()
        section_content_lower = section_content_lower.replace(section_name.lower(), '', 1).strip()
        sections_lower[section_name] = section_content_lower

        # original cased version for display
        content_orig = re.sub(r'\s+', ' ', text_orig[start:end]).strip()
        name_orig = re.sub(r'\s+', ' ', filtered_matches[i]).strip()
        content_orig = content_orig.replace(name_orig, '', 1).strip()
        sections_display[section_name] = content_orig

    # Fallback if extraction finds nothing
    if len(sections_lower) == 0:
        sections_lower = {"full paper": text_lower}
        sections_display = {"Full Paper": text_orig}

    return text_orig, sections_lower, sections_display, path


# ─── SUMMARIZATION (Your exact code) ───
def summarize_sections(sections: dict, api_key: str):
    llama_instant = "llama-3.1-8b-instant"
    llama_versatile = "llama-3.3-70b-versatile"
    gpt_oss = "openai/gpt-oss-120b"
    response_dict = {}

    model = ChatGroq(model=gpt_oss, api_key=api_key)
    agent = create_agent(model=model, response_format=Section)

    for key, value in sections.items():
        response = agent.invoke({"messages": [{"role": "system", "content": "You are a helpful assistant that summarizes research articles and gives key points."}, {
                                "role": "user", "content": value}]})
        response_dict[key] = response
        time.sleep(15)

    return response_dict


# ─── RAG (Your exact code) ───
def build_rag(pdf_path: str, api_key: str):
    file_path = pdf_path
    loader = PyPDFLoader(file_path)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        add_start_index=True,
    )
    all_splits = text_splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(all_splits, embeddings)

    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.0, api_key=api_key)

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 10}
    )

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
    )

    return vector_store, qa_chain