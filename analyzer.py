"""Rule-based academic document analysis. No AI or machine learning is used."""
import re
from typing import Literal

from pydantic import BaseModel

MAX_CHARS = 100_000
SHORT_WORDS = 150       # below this, a document is flagged as very short
THIN_WORDS = 30         # below this, a section is flagged as thin

DocumentType = Literal["research_paper", "project_report", "essay"]

# document type -> (required sections, target word count)
RUBRICS: dict[str, tuple[list[str], int]] = {
    "research_paper": (["Abstract", "Introduction", "Literature Review", "Methodology",
                        "Results", "Discussion", "Conclusion", "References"], 1500),
    "project_report": (["Abstract", "Introduction", "Objectives", "Methodology",
                        "Implementation", "Results", "Conclusion", "References"], 1500),
    "essay": (["Introduction", "Body", "Conclusion", "References"], 600),
}

ALIASES: dict[str, set[str]] = {
    "Abstract": {"abstract", "summary", "executive summary"},
    "Introduction": {"introduction", "background"},
    "Literature Review": {"literature review", "related work", "literature survey"},
    "Objectives": {"objectives", "objective", "aims", "aims and objectives"},
    "Methodology": {"methodology", "methods", "method", "materials and methods"},
    "Implementation": {"implementation", "system design", "design and implementation"},
    "Body": {"body", "main body", "discussion", "analysis", "argument"},
    "Results": {"results", "findings", "results and discussion"},
    "Discussion": {"discussion", "analysis", "results and discussion"},
    "Conclusion": {"conclusion", "conclusions", "conclusion and future work"},
    "References": {"references", "bibliography", "works cited"},
}
KNOWN_HEADINGS = set().union(*ALIASES.values())

ADVICE = {
    "Abstract": "Summarise the problem, method, main result and conclusion.",
    "Introduction": "State the context, the problem and why it matters.",
    "Literature Review": "Compare relevant prior work and identify the gap you address.",
    "Objectives": "List specific, measurable objectives.",
    "Methodology": "Explain data, tools and procedure so others can repeat the work.",
    "Implementation": "Describe the architecture, key components and decisions.",
    "Body": "Develop each argument in its own paragraph with evidence.",
    "Results": "Report findings with figures or tables, without overstating them.",
    "Discussion": "Interpret the findings, compare with prior work and state limitations.",
    "Conclusion": "Answer the research question and suggest future work.",
    "References": "List every cited source in one consistent citation style.",
}

LIMITATIONS = ("Rule-based checks only (no AI). Detects English headings and counts words; "
               "it does not judge accuracy, argument quality, originality or plagiarism.")


class Section(BaseModel):
    name: str
    present: bool
    word_count: int


class Analysis(BaseModel):
    document_type: str
    word_count: int
    is_short: bool
    sections: list[Section]
    missing_sections: list[str]
    thin_sections: list[str]
    in_text_citations: int
    reference_entries: int
    limitations: str = LIMITATIONS


class Suggestion(BaseModel):
    priority: Literal["high", "medium", "low"]
    area: str
    suggestion: str


class Suggestions(BaseModel):
    document_type: str
    total: int
    suggestions: list[Suggestion]
    limitations: str = LIMITATIONS


class Score(BaseModel):
    document_type: str
    score: int
    rating: str
    section_points: float   # out of 70
    length_points: float    # out of 20
    citation_points: float  # out of 10
    limitations: str = LIMITATIONS


def count_words(text: str) -> int:
    return sum(1 for token in text.split() if any(c.isalnum() for c in token))


def parse_heading(line: str) -> tuple[str | None, int, str]:
    """Return (heading name or None, level, text on the same line after a colon)."""
    text = line.strip()
    marks = re.match(r"#{1,6}(?=\s)", text)
    level = len(marks.group()) if marks else 0
    text = text.lstrip("#").strip().replace("**", "")
    text = re.sub(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+", "", text)
    head, colon, rest = text.partition(":")
    name = " ".join(head.lower().replace("&", "and").split())
    if name in KNOWN_HEADINGS and (colon or head == text):
        return name, level, rest.strip()
    return None, level, ""


def split_sections(text: str) -> list[tuple[str, str]]:
    """Split text into (heading, body) pairs. Subsections stay with their parent."""
    found: list[tuple[str, list[str]]] = []
    current_level, active, fenced = 0, False, False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        name, level, rest = parse_heading(line)
        if name:
            found.append((name, [rest]))
            current_level, active = level, True
        elif level and level <= current_level:
            active = False   # an unrelated heading ends the section
        elif active and not level:
            found[-1][1].append(line)
    return [(name, "\n".join(body)) for name, body in found]


def validate(text: str, document_type: str) -> str:
    if not isinstance(text, str):
        raise ValueError("text must be a string.")
    if document_type not in RUBRICS:
        raise ValueError(f"document_type must be one of: {', '.join(RUBRICS)}.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"text is too long (maximum {MAX_CHARS} characters).")
    if not count_words(text):
        raise ValueError("text is empty. Provide the document content.")
    return text


def analyze(text: str, document_type: str = "research_paper") -> Analysis:
    validate(text, document_type)
    parts = split_sections(text)
    sections = []
    for required in RUBRICS[document_type][0]:
        bodies = [body for name, body in parts if name in ALIASES[required]]
        sections.append(Section(name=required, present=bool(bodies),
                                word_count=sum(map(count_words, bodies))))
    references = "\n".join(b for n, b in parts if n in ALIASES["References"])
    reference_lines = set(references.splitlines())
    prose = "\n".join(line for line in text.splitlines() if line not in reference_lines)
    citations = re.findall(r"\[\d+(?:\s*[,-]\s*\d+)*\]|\([A-Z][^()]{0,60}?\b(?:19|20)\d{2}[a-z]?\)", prose)
    words = count_words(text)
    return Analysis(
        document_type=document_type,
        word_count=words,
        is_short=words < SHORT_WORDS,
        sections=sections,
        missing_sections=[s.name for s in sections if not s.present],
        thin_sections=[s.name for s in sections
                       if s.present and s.name != "References" and s.word_count < THIN_WORDS],
        in_text_citations=len(citations),
        reference_entries=sum(1 for line in references.splitlines() if count_words(line) >= 3),
    )


def suggest(text: str, document_type: str = "research_paper") -> Suggestions:
    result = analyze(text, document_type)
    items: list[Suggestion] = []

    def add(priority, area, message):
        items.append(Suggestion(priority=priority, area=area, suggestion=message))

    for name in result.missing_sections:
        add("high", name, f"Add the missing '{name}' section. {ADVICE[name]}")
    for name in result.thin_sections:
        add("medium", name, f"Expand '{name}' (under {THIN_WORDS} words). {ADVICE[name]}")
    target = RUBRICS[document_type][1]
    if result.word_count < target:
        add("high" if result.is_short else "low", "Length",
            f"Document has {result.word_count} words; the rubric target is {target}.")
    if not result.in_text_citations:
        add("medium", "Citations", "Add in-text citations such as [1] or (Kumar, 2024).")
    if "References" not in result.missing_sections and not result.reference_entries:
        add("medium", "References", "The References section has no entries. List your sources.")
    return Suggestions(document_type=document_type, total=len(items), suggestions=items)


def score(text: str, document_type: str = "research_paper") -> Score:
    result = analyze(text, document_type)
    credit = 0.0
    for s in result.sections:
        if not s.present:
            continue
        if s.name == "References":
            credit += 1 if result.reference_entries else 0.5
        else:
            credit += 1 if s.word_count >= THIN_WORDS else 0.5 if s.word_count else 0
    section_points = round(70 * credit / len(result.sections), 1)
    length_points = round(20 * min(1, result.word_count / RUBRICS[document_type][1]), 1)
    citation_points = 5.0 * bool(result.in_text_citations) + 5.0 * bool(result.reference_entries)
    total = int(section_points + length_points + citation_points + 0.5)
    rating = ("Excellent" if total >= 85 else "Good" if total >= 70
              else "Needs improvement" if total >= 50 else "Incomplete")
    return Score(document_type=document_type, score=total, rating=rating,
                 section_points=section_points, length_points=length_points,
                 citation_points=citation_points)
