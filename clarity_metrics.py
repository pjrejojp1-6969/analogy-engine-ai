"""
Pure-Python clarity and readability metrics calculator for AnalogyEngine AI.
Computes Flesch-Kincaid Grade Level and a 0-100 Clarity Score without external NLP libraries.
"""

import re


def count_syllables(word: str) -> int:
    """Estimate syllable count in an English word using vowel-group heuristics."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    if len(cleaned) <= 3:
        return 1

    cleaned = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", cleaned)
    cleaned = re.sub(r"^y", "", cleaned)

    vowel_groups = re.findall(r"[aeiouy]{1,2}", cleaned)
    return max(1, len(vowel_groups))


def analyze_clarity(text: str) -> dict:
    """Calculate word count, Flesch-Kincaid Grade Level, and a 0-100 Clarity Score."""
    if not text or not text.strip():
        return {
            "word_count": 0,
            "sentence_count": 0,
            "grade_level": 0.0,
            "clarity_score": 0,
            "label": "No text",
        }

    words = re.findall(r"[A-Za-z0-9'-]+", text)
    word_count = len(words)
    raw_sentences = re.split(r"[.!?]+|\n+", text.strip())
    sentences = [s.strip() for s in raw_sentences if re.search(r"[A-Za-z0-9]", s)]
    sentence_count = max(1, len(sentences))

    if word_count == 0:
        return {
            "word_count": 0,
            "sentence_count": 0,
            "grade_level": 0.0,
            "clarity_score": 0,
            "label": "No text",
        }

    total_syllables = sum(count_syllables(w) for w in words)
    avg_sentence_length = word_count / sentence_count
    avg_syllables_per_word = total_syllables / word_count

    fk_grade = (0.39 * avg_sentence_length) + (11.8 * avg_syllables_per_word) - 15.59
    fk_grade = round(max(1.0, min(20.0, fk_grade)), 1)

    # Flesch Reading Ease mapped cleanly to a 0-100 Clarity Score
    reading_ease = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
    clarity_score = int(round(max(15, min(99, reading_ease))))

    if clarity_score >= 75:
        label = "Crystal Clear"
    elif clarity_score >= 60:
        label = "Easy to Grasp"
    elif clarity_score >= 45:
        label = "Moderate"
    else:
        label = "Dense"

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "grade_level": fk_grade,
        "clarity_score": clarity_score,
        "label": label,
    }
