import re


def split_into_sentences(text: str):
    """
    Split text into sentences using punctuation.
    """
    if not text:
        return []

    # Split on ., ?, !
    sentences = re.split(r'(?<=[.!?])\s+', text)

    # Clean sentences
    sentences = [s.strip() for s in sentences if s.strip()]

    return sentences


def create_chunks(text: str, max_words: int = 120):
    """
    Create meaningful chunks from text using sentence boundaries.
    """

    sentences = split_into_sentences(text)

    chunks = []
    current_chunk = []
    current_length = 0

    for sentence in sentences:
        word_count = len(sentence.split())

        # If adding sentence exceeds limit → new chunk
        if current_length + word_count > max_words and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            current_length = 0

        current_chunk.append(sentence)
        current_length += word_count

    # Add last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


def get_last_chunk(text: str, max_words: int = 120):
    """
    Get only the most recent chunk (for real-time processing).
    """

    chunks = create_chunks(text, max_words)

    if not chunks:
        return ""

    return chunks[-1]


def get_full_context(text: str, max_words: int = 300):
    """
    Get trimmed full context for deeper analysis.
    """

    words = text.split()

    if len(words) <= max_words:
        return text

    return " ".join(words[-max_words:])