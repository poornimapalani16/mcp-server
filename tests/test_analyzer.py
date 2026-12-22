from pathlib import Path

import pytest

import analyzer

SAMPLE = (Path(__file__).parent.parent / "samples" / "sample_paper.md").read_text(encoding="utf-8")


def complete(kind):
    sections, target = analyzer.RUBRICS[kind]
    words = "evidence " * (target // (len(sections) - 1) + 5)
    body = "".join(f"# {s}\n{words} [1]\n" for s in sections if s != "References")
    return body + "# References\n[1] A. Kumar, A study, 2024.\n"


@pytest.mark.parametrize("kind", list(analyzer.RUBRICS))
def test_complete_document_scores_100(kind):
    assert analyzer.analyze(complete(kind), kind).missing_sections == []
    assert analyzer.score(complete(kind), kind).score == 100
    assert analyzer.suggest(complete(kind), kind).total == 0


def test_sample_reports_missing_sections():
    result = analyzer.analyze(SAMPLE)
    assert result.missing_sections == ["Literature Review", "Discussion"]
    assert result.in_text_citations == 2
    assert result.reference_entries == 2
    assert 0 < analyzer.score(SAMPLE).score < 100


@pytest.mark.parametrize("text", ["", "   \n\t ", "### !!! ..."])
def test_empty_rejected(text):
    with pytest.raises(ValueError, match="empty"):
        analyzer.analyze(text)


@pytest.mark.parametrize("text", [None, 5, ["a"], b"abc"])
def test_wrong_text_type(text):
    with pytest.raises(ValueError, match="string"):
        analyzer.analyze(text)


def test_unknown_document_type():
    with pytest.raises(ValueError, match="document_type"):
        analyzer.score("hello", "thesis")


def test_length_limit():
    analyzer.validate("a" * analyzer.MAX_CHARS, "essay")
    with pytest.raises(ValueError, match="too long"):
        analyzer.analyze("a" * (analyzer.MAX_CHARS + 1))


def test_short_document():
    result = analyzer.analyze("Just one short line.")
    assert result.is_short and len(result.missing_sections) == 8
    assert analyzer.score("Just one short line.").score == 0


@pytest.mark.parametrize("line", ["Abstract", "## 1. ABSTRACT", "**Abstract**", "Abstract: we test.",
                                  "I. Abstract", "Executive Summary"])
def test_heading_styles(line):
    assert "Abstract" not in analyzer.analyze(line + "\nsome words").missing_sections


def test_word_in_sentence_is_not_a_heading():
    assert "Results" in analyzer.analyze("The results were good.").missing_sections


def test_heading_in_code_block_ignored():
    assert "Abstract" in analyzer.analyze("```\n# Abstract\n```\ntext").missing_sections


def test_subsections_count_towards_parent():
    result = analyzer.analyze("# Methodology\n## Data\n" + "word " * 40)
    assert "Methodology" not in result.thin_sections


def test_empty_sections_earn_nothing():
    text = "\n".join(f"# {s}" for s in analyzer.RUBRICS["essay"][0][:3]) + "\nx"
    assert analyzer.score(text, "essay").section_points < 20


def test_author_year_citation_and_unicode():
    assert analyzer.analyze("கல்வி ஆய்வு (Kumar, 2024)").in_text_citations == 1
