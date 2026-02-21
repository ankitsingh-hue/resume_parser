import os
from pdfminer.high_level import extract_text
from docx import Document

def extract_resume_text(path):
    try:
        if path.endswith(".pdf"):
            return extract_text(path)

        elif path.endswith(".docx"):
            doc = Document(path)
            return "\n".join(p.text for p in doc.paragraphs)

        elif path.endswith(".txt"):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()

    finally:
        if os.path.exists(path):
            os.remove(path)