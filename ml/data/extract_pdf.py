"""Extract text from PDF/DOCX resumes into a unified CSV."""

import re
import sys
from pathlib import Path

import pandas as pd

DATA_RAW = Path("data/raw")
OUTPUT = DATA_RAW / "resumes_text.csv"


def extract_from_csv(path: Path) -> pd.DataFrame:
    """Resume dataset from Kaggle already has raw text — just standardize."""
    df = pd.read_csv(path)
    # Kaggle dataset columns: Category, Resume
    if "Resume" in df.columns:
        df = df.rename(columns={"Resume": "raw_text", "Category": "category"})
    df["source"] = "kaggle_csv"
    return df[["category", "raw_text", "source"]]


def extract_from_pdf(pdf_path: Path) -> str:
    """Extract text from a single PDF file."""
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    except ImportError:
        try:
            import PyPDF2
            with open(pdf_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                return "\n".join(
                    page.extract_text() or "" for page in reader.pages
                )
        except ImportError:
            print("Install pdfplumber or PyPDF2: pip install pdfplumber")
            return ""


def extract_from_docx(docx_path: Path) -> str:
    """Extract text from a DOCX file."""
    try:
        from docx import Document
        doc = Document(docx_path)
        return "\n".join(p.text for p in doc.paragraphs)
    except ImportError:
        print("Install python-docx: pip install python-docx")
        return ""


def process_pdf_folder(folder: Path) -> pd.DataFrame:
    """Process a folder of PDF/DOCX files."""
    records = []
    for f in folder.glob("**/*.pdf"):
        records.append({"category": f.parent.name, "raw_text": extract_from_pdf(f), "source": "pdf"})
    for f in folder.glob("**/*.docx"):
        records.append({"category": f.parent.name, "raw_text": extract_from_docx(f), "source": "docx"})
    return pd.DataFrame(records)


def main():
    dfs = []

    csv_path = DATA_RAW / "resumes.csv"
    if csv_path.exists():
        print(f"Processing CSV dataset: {csv_path}")
        dfs.append(extract_from_csv(csv_path))

    pdf_folder = DATA_RAW / "pdfs"
    if pdf_folder.exists():
        print(f"Processing PDF folder: {pdf_folder}")
        dfs.append(process_pdf_folder(pdf_folder))

    if not dfs:
        print("No data found in data/raw/. Run: python ml/data/download_data.py")
        sys.exit(1)

    df = pd.concat(dfs, ignore_index=True)
    df = df[df["raw_text"].str.strip().str.len() > 50]  # filter empty
    df["resume_id"] = range(len(df))

    df.to_csv(OUTPUT, index=False)
    print(f"[OK] Extracted {len(df)} resumes → {OUTPUT}")


if __name__ == "__main__":
    main()
