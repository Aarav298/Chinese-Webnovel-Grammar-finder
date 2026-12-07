"""This module provides services to split text into paragraphs and sentences."""

import re


def split_paragraphs(chapter: str) -> list[str]:
    return [
        paragraph.strip()
        for paragraph in re.split(r"\n+", chapter)
        if paragraph.strip()
    ]


SENTENCE_ENDINGS = {"。", "！", "？", "!", "?"}
CLOSING_MARKS = set("”’」』》〉）】〕}")


def split_sentences(paragraphs: list[str]) -> list[list[str]]:
    sentences_by_paragraph = []

    for paragraph in paragraphs:
        sentences = []
        start = 0
        i = 0
        n = len(paragraph)

        while i < n:
            if paragraph[i] in SENTENCE_ENDINGS:
                i += 1
            elif paragraph.startswith("……", i):
                i += 2
            elif paragraph[i] == "…":
                i += 1
            elif paragraph.startswith("...", i):
                i += 3
            else:
                i += 1
                continue

            while i < n:
                if paragraph[i] in SENTENCE_ENDINGS:
                    i += 1
                elif paragraph[i] == "…":
                    i += 1
                elif paragraph[i] == ".":
                    if paragraph.startswith("...", i):
                        i += 3
                    else:
                        break
                else:
                    break

            while i < n and paragraph[i] in CLOSING_MARKS:
                i += 1

            sentence = paragraph[start:i].strip()
            if sentence:
                sentences.append(sentence)

            start = i

        remaining = paragraph[start:].strip()
        if remaining:
            sentences.append(remaining)

        if sentences:
            sentences_by_paragraph.append(sentences)

    return sentences_by_paragraph

def index_sentences(sentences: list[list[str]]) -> list[list[dict[str, int | str]]]:
    indexed_sentences = []

    i = 0

    for paragraph in sentences:
        paragraph_sentences = []

        for sentence in paragraph:
            paragraph_sentences.append({
                "index": i,
                "text": sentence
            })
            i += 1

        indexed_sentences.append(paragraph_sentences)

    return indexed_sentences

def convert_text_to_indexed_sentences(chapter: str) -> list[list[dict[str, int | str]]]:
    paragraphs = split_paragraphs(chapter)
    sentences = split_sentences(paragraphs)
    return index_sentences(sentences)