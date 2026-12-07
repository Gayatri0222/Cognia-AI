import json
import re
from pathlib import Path


KNOWLEDGE_FILE = Path(__file__).parent / "knowledge_base.json"


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "what", "how", "why", "when", "where", "who",
    "can", "could", "would", "should", "do", "does",
    "did", "explain", "tell", "me", "about", "please",
    "in", "on", "at", "to", "for", "of", "and", "or",
    "with", "from", "give", "show", "make", "create",
    "write", "difference", "between", "example"
}


def load_knowledge_base():

    knowledge_files = [
        KNOWLEDGE_FILE,
        Path(__file__).parent / "general_knowledge.json"
    ]

    all_knowledge = []

    for file_path in knowledge_files:

        if not file_path.exists():
            continue

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

            all_knowledge.extend(data)

    return all_knowledge


def normalize_text(text):

    text = str(text).lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    words = text.split()

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]




def retrieve_knowledge(question):

    knowledge = load_knowledge_base()

    question_words = set(normalize_text(question))

    if not question_words:
        return None

    question_text = " ".join(normalize_text(question))

    is_recipe_request = bool(
        re.search(
            r"\b(recipe|ingredients|cook|cooking|prepare|preparation)\b",
            question,
            re.IGNORECASE
        )
    )

    # In SQL code-generation requests, SQL identifies the language,
    # not necessarily the subject of the question.
    if re.search(
        r"\b(write|generate|create)\b.*\b(sql|query)\b",
        question,
        re.IGNORECASE
    ):
        question_words.discard("sql")
        question_text = " ".join(
            word for word in question_text.split()
            if word != "sql"
        )

    generic_recipe_words = {
        "recipe", "ingredients", "ingredient",
        "cook", "cooking", "prepare", "preparation",
        "method", "steps", "instructions"
    }

    results = []

    for item in knowledge:

        keywords_list = item.get("keywords", [])
        topic_text = item.get("topic", "")

        keyword_words = set(
            normalize_text(" ".join(keywords_list))
        )

        topic_words = set(normalize_text(topic_text))

        if is_recipe_request:

            if not item.get("recipe"):
                continue

            dish_words = (
                keyword_words | topic_words
            ) - generic_recipe_words

            if not question_words.intersection(dish_words):
                continue

        keyword_matches = question_words & keyword_words
        topic_matches = question_words & topic_words

        # Accept an exact topic match.
        normalized_topic = " ".join(normalize_text(topic_text))

        exact_topic_match = (
            normalized_topic != ""
            and normalized_topic in question_text
        )

        # Do not use general content words to select knowledge.
        matched_words = keyword_matches | topic_matches

        if not exact_topic_match and len(matched_words) < 2:
            continue

        score = (
            len(keyword_matches) * 3
            + len(topic_matches) * 2
        )

        # Give additional weight to exact multi-word keywords.
        for keyword in keywords_list:

            keyword_normalized = " ".join(
                normalize_text(keyword)
            )

            if (
                len(keyword_normalized.split()) > 1
                and keyword_normalized in question_text
            ):
                score += 3

        if exact_topic_match:
            score += 5

        if score > 0:

            results.append({
                "topic": item["topic"],
                "content": item["content"],
                "steps": item.get("steps", []),
                "example": item.get("example"),
                "recipe": item.get("recipe"),
                "answer_mode": item.get("answer_mode"),
                "score": score
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    if not results:
        return None

    return results[0]

