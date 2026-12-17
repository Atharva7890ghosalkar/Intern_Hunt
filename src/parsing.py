from __future__ import annotations

import re

from .config import TARGET_ROLES

EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_emails(text: str) -> list[str]:
    found = []
    for email in EMAIL_RE.findall(text):
        normalized = email.strip(".,;:()[]{}<>").lower()
        if normalized not in found:
            found.append(normalized)
    return found


def detect_role(text: str) -> str | None:
    lower = text.lower()
    for role in TARGET_ROLES:
        if role in lower:
            return canonical_role(role)
    return None


def canonical_role(role: str) -> str:
    role = role.lower()
    if role in {"aiml intern", "ai ml intern", "ai/ml intern", "artificial intelligence intern", "ml intern"}:
        return "AI/ML Intern"
    if role in {"data science intern", "data scientist intern"}:
        return "Data Science Intern"
    if role == "machine learning intern":
        return "Machine Learning Intern"
    if role in {"python developer intern", "python intern"}:
        return "Python Developer Intern"
    return role.title()


def detect_location(text: str) -> str | None:
    match = re.search(
        r"(?:location|located at|based in)\s*[:\-]?\s*([A-Za-z0-9(), .\-/]{2,60}?)"
        r"(?=\s+(?:email|contact|working|open|interested|experience|duration|work mode|stipend|what you|who can|role|internship|eligibility)\b|\s*[|\u2022#\U0001F300-\U0001FAFF]|$)",
        text,
        re.I,
    )
    if not match:
        return None
    value = match.group(1).strip(" .,-|/")
    return value[:80] if value else None


def detect_company(text: str) -> str | None:
    patterns = [
        r"(?:[Oo]pportunity [Ss]ummary|[Hh]iring [Aa]lert|[Jj]ob [Aa]lert)\s*[:|\-]?\s*([A-Z][A-Za-z0-9& .'\-]{1,50}?)\s+(?:is|are)\s+(?:hiring|looking\s+for|offering)\b",
        r"([A-Z][A-Za-z0-9& .'\-]{1,50}?)\s+(?:is|are)\s+(?:hiring|looking\s+for|offering)\b",
        r"\b(?:[Ii]ntern(?:ship)?|[Hh]iring|[Jj]oin|[Ww]ork)\s+(?:at|with)\s+([A-Z][A-Za-z0-9& .'\-]{1,50}?)(?=[!.,\n]|(?:\s+(?:as|for|team|is|are|in|to|this|who)\b)|$)",
        r"\b[Ww]e\s+at\s+([A-Z][A-Za-z0-9& .'\-]{1,50}?)(?=[!.,\n]|\s|$)",
        r"@[ ]*([A-Z][A-Za-z0-9& .'\-]{1,40}?)(?=\s*[|,\n!])",
    ]
    noise_prefixes = (
        "opportunity summary ",
        "hiring alert ",
        "job alert ",
        "ml intern ",
        "ai/ml intern ",
        "aiml intern ",
        "data science intern ",
        "python developer intern ",
        "python intern ",
        "intern ",
    )
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            company = match.group(1).strip(" .,-|")
            lower = company.lower()
            for prefix in noise_prefixes:
                if lower.startswith(prefix):
                    company = company[len(prefix) :].strip(" .,-|")
                    lower = company.lower()
            if len(company) >= 2:
                return company[:60]
    return None


def parse_post(text: str) -> dict | None:
    cleaned = clean_text(text)
    emails = extract_emails(cleaned)
    role = detect_role(cleaned)
    if not emails or not role:
        return None
    return {
        "role": role,
        "emails": emails,
        "company": detect_company(cleaned),
        "location": detect_location(cleaned),
        "post_text": cleaned,
    }
