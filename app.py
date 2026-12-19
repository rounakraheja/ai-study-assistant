import re
from collections import Counter

import streamlit as st
from pypdf import PdfReader

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "if", "while", "with", "of", "at",
    "by", "for", "in", "into", "on", "to", "from", "is", "are", "was", "were",
    "be", "been", "being", "it", "its", "this", "that", "these", "those",
    "as", "can", "will", "would", "should", "may", "might", "than", "then",
    "so", "such", "also", "very", "just", "about", "over", "under", "between",
}


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def summarize(text, max_sentences=5):
    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return sentences

    words = re.findall(r"[a-zA-Z]+", text.lower())
    freq = Counter(w for w in words if w not in STOP_WORDS and len(w) > 2)

    scored = []
    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[a-zA-Z]+", sentence.lower())
        score = sum(freq[w] for w in sentence_words if w in freq)
        scored.append((score, index, sentence))

    best = sorted(scored, reverse=True)[:max_sentences]
    return [sentence for _, _, sentence in sorted(best, key=lambda item: item[1])]


def keywords(text, count=10):
    words = re.findall(r"[a-zA-Z]+", text.lower())
    freq = Counter(w for w in words if w not in STOP_WORDS and len(w) > 3)
    return [word for word, _ in freq.most_common(count)]


def make_questions(text, count=5):
    sentences = split_sentences(text)
    questions = []
    for sentence in sentences:
        clean = sentence.rstrip(".!?")
        if len(clean.split()) >= 6:
            questions.append(f"What is meant by: \"{clean}\"?")
        if len(questions) >= count:
            break
    return questions


st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="centered")
st.title("📚 AI Study Assistant")
st.write("Paste your notes or upload a PDF and get a quick summary, important keywords, and revision questions.")
st.write("Made by Rounak Raheja")

uploaded_pdf = st.file_uploader("Upload notes PDF (optional)", type=["pdf"])
notes = st.text_area("Paste your study notes here", height=260)

if uploaded_pdf is not None:
    reader = PdfReader(uploaded_pdf)
    pdf_text = "\n".join((page.extract_text() or "") for page in reader.pages)
    if pdf_text.strip():
        notes = pdf_text
        st.success(f"PDF loaded: {len(reader.pages)} page(s)")
    else:
        st.warning("Could not read text from this PDF. Please paste notes instead.")
summary_size = st.slider("Summary sentences", min_value=3, max_value=10, value=5)

if st.button("Generate Study Material"):
    if not notes.strip():
        st.warning("Please paste some notes first.")
    else:
        st.subheader("Summary")
        for sentence in summarize(notes, summary_size):
            st.write(f"- {sentence}")

        st.subheader("Important Keywords")
        words = keywords(notes)
        st.write(", ".join(words) if words else "No keywords found.")

        st.subheader("Revision Questions")
        for number, question in enumerate(make_questions(notes), start=1):
            st.write(f"{number}. {question}")
