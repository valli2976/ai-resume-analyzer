"""Core logic: extract resume text, then score it against a job description."""
import io
import re

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# canonical skill name -> spellings to look for
SKILLS = {
    "Python": ["python"], "Java": ["java"], "C++": ["c++"], "JavaScript": ["javascript"],
    "SQL": ["sql", "mysql", "postgresql"], "HTML": ["html"], "CSS": ["css"],
    "React": ["react", "react.js", "reactjs"], "Node.js": ["node.js", "nodejs"],
    "Git": ["git", "github"], "Linux": ["linux"], "Docker": ["docker"],
    "Kubernetes": ["kubernetes"], "AWS": ["aws", "amazon web services"],
    "Machine Learning": ["machine learning"], "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"], "Computer Vision": ["computer vision"],
    "PyTorch": ["pytorch"], "TensorFlow": ["tensorflow"],
    "scikit-learn": ["scikit-learn", "sklearn"], "Pandas": ["pandas"], "NumPy": ["numpy"],
    "Data Structures": ["data structures", "dsa"], "Algorithms": ["algorithms"],
    "Operating Systems": ["operating systems"], "Computer Networks": ["computer networks"],
    "Cybersecurity": ["cybersecurity", "information security"],
    "REST APIs": ["rest api", "rest apis", "restful"],
}

SECTIONS = {
    "Education": ["education", "academic background"],
    "Skills": ["skills", "technical skills"],
    "Experience": ["experience", "work experience", "internships", "internship"],
    "Projects": ["projects", "academic projects"],
}


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        lines += [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n".join(lines)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Upload a PDF, DOCX or TXT file.")


def find_skills(text: str) -> set:
    low = re.sub(r"\s+", " ", text.lower())
    return {
        skill for skill, names in SKILLS.items()
        if any(re.search(rf"(?<![\w+]){re.escape(n)}(?![\w+])", low) for n in names)
    }


def find_sections(text: str) -> dict:
    headings = {line.strip().strip(":").lower() for line in text.splitlines()}
    return {section: any(n in headings for n in names) for section, names in SECTIONS.items()}


def tfidf_similarity(a: str, b: str) -> float:
    words = list(ENGLISH_STOP_WORDS)
    try:
        matrix = TfidfVectorizer(stop_words=words, ngram_range=(1, 2)).fit_transform([a, b])
    except ValueError:  # no usable words
        return 0.0
    return float(cosine_similarity(matrix[0], matrix[1])[0, 0])


def semantic_similarity(a: str, b: str):
    """Embedding similarity, or None if the optional model is unavailable."""
    try:
        from sentence_transformers import SentenceTransformer, util
        model = SentenceTransformer("all-MiniLM-L6-v2")

        def embed(text):
            words = text.split()
            chunks = [" ".join(words[i:i + 150]) for i in range(0, len(words), 150)] or [""]
            return model.encode(chunks, convert_to_tensor=True).mean(dim=0)

        return max(0.0, float(util.cos_sim(embed(a), embed(b))))
    except (ImportError, OSError):
        return None


def analyze(resume: str, job: str, use_semantic: bool = False) -> dict:
    if not resume.strip() or not job.strip():
        raise ValueError("Both resume text and job description are required.")

    have, need = find_skills(resume), find_skills(job)
    matched, missing = sorted(have & need), sorted(need - have)
    similarity = semantic_similarity(resume, job) if use_semantic else None
    method = "semantic embeddings"
    if similarity is None:
        similarity, method = tfidf_similarity(resume, job), "TF-IDF"

    sections = find_sections(resume)
    section_score = sum(sections.values()) / len(sections)
    if need:
        score = 0.6 * len(matched) / len(need) + 0.25 * similarity + 0.15 * section_score
    else:  # no known skills in the job description, so don't score on them
        score = 0.75 * similarity + 0.25 * section_score

    tips = []
    if missing:
        tips.append(f"Add these if you really have them: {', '.join(missing)}.")
    absent = [s for s, found in sections.items() if not found]
    if absent:
        tips.append(f"No clear heading found for: {', '.join(absent)}.")
    if not re.search(r"\d+\s*%|\b\d+\+|\b\d+x\b", resume):
        tips.append("Add measurable results, such as 'cut runtime by 30%'.")
    if not re.search(r"[\w.+-]+@[\w-]+\.\w+", resume):
        tips.append("Add an email address.")

    return {
        "score": round(100 * score), "method": method, "matched": matched,
        "missing": missing, "sections": sections, "tips": tips,
    }
