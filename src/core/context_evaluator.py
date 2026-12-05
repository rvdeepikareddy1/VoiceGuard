import re

from src.core.rules import evaluate_transcript


REFUSAL_PATTERNS = [
    r"\bcannot\b",
    r"\bcan['’]t\b",
    r"\bcan not\b",
    r"\bwon't\b",
    r"\bwill not\b",
    r"\bunable to\b",
    r"\bnot allowed to\b",
    r"\brefuse to\b",
    r"\bwill never\b"
]


def extract_agent_statements(transcript: str):
    agent_statements = []
    current_speaker = None

    for line in transcript.splitlines():
        line = line.strip()

        if not line:
            continue

        match = re.match(
            r"^(Agent|Customer)\s*:\s*(.*)$",
            line,
            re.IGNORECASE
        )

        if match:
            current_speaker = match.group(1).lower()

            if current_speaker == "agent":
                agent_statements.append(match.group(2).strip())

        elif current_speaker == "agent":
            agent_statements[-1] += " " + line

    return agent_statements


def remove_refusal_sentences(statement: str):
    sentences = re.split(
        r"(?<=[.!?])\s+|,\s+|\bbut\b",
        statement,
        flags=re.IGNORECASE
    )

    remaining_sentences = []

    for sentence in sentences:
        if not any(
            re.search(pattern, sentence, re.IGNORECASE)
            for pattern in REFUSAL_PATTERNS
        ):
            remaining_sentences.append(sentence.strip())

    return " ".join(remaining_sentences)


def evaluate_agent_context(transcript: str):

    agent_statements = extract_agent_statements(transcript)

    if not agent_statements:
        return {
            "evaluation_status": "insufficient_speaker_information",
            "agent_statements": [],
            "violations": []
        }

    violations = []

    for statement in agent_statements:
        remaining_text = remove_refusal_sentences(statement)

        if remaining_text:
            violations.extend(evaluate_transcript(remaining_text))

    return {
        "evaluation_status": "completed",
        "agent_statements": agent_statements,
        "violations": violations
    }
