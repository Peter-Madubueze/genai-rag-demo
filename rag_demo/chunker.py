"""Split documents into overlapping, heading-aware chunks."""

from __future__ import annotations

import re

from rag_demo.models import Chunk, Document

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def _split_sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    current_heading = "Overview"
    current_lines: list[str] = []

    for line in text.splitlines():
        match = HEADING_RE.match(line.strip())
        if match:
            body = "\n".join(current_lines).strip()
            if body:
                sections.append((current_heading, body))
            level = len(match.group(1))
            heading = match.group(2).strip()
            # A leading H1 is the document title; keep the opening body as Overview.
            current_heading = "Overview" if level == 1 else (heading or current_heading)
            current_lines = []
            continue
        current_lines.append(line)

    body = "\n".join(current_lines).strip()
    if body:
        sections.append((current_heading, body))
    return sections


def _paragraphs(text: str) -> list[str]:
    parts = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    return parts or ([text.strip()] if text.strip() else [])


def _window_paragraphs(paragraphs: list[str], chunk_size: int, overlap: int) -> list[str]:
    if not paragraphs:
        return []

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    def flush() -> None:
        nonlocal current, current_len
        if not current:
            return
        chunks.append("\n\n".join(current).strip())
        if overlap <= 0:
            current = []
            current_len = 0
            return
        kept: list[str] = []
        kept_len = 0
        for paragraph in reversed(current):
            extra = len(paragraph) + (2 if kept else 0)
            if kept and kept_len + extra > overlap:
                break
            kept.append(paragraph)
            kept_len += extra
            if kept_len >= overlap:
                break
        current = list(reversed(kept))
        current_len = kept_len

    for paragraph in paragraphs:
        addition = len(paragraph) + (2 if current else 0)
        if current and current_len + addition > chunk_size:
            flush()
            addition = len(paragraph) + (2 if current else 0)
        current.append(paragraph)
        current_len += addition

    if current:
        text = "\n\n".join(current).strip()
        if not chunks or text != chunks[-1]:
            chunks.append(text)
    return chunks


def chunk_document(document: Document, chunk_size: int = 700, overlap: int = 120) -> list[Chunk]:
    chunks: list[Chunk] = []
    index = 0
    for heading, body in _split_sections(document.text):
        for piece in _window_paragraphs(_paragraphs(body), chunk_size, overlap):
            chunks.append(
                Chunk(
                    chunk_id=f"{document.document_id}:{index}",
                    document_id=document.document_id,
                    title=document.title,
                    source=document.source,
                    heading=heading,
                    text=piece,
                    index=index,
                )
            )
            index += 1
    return chunks


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 700,
    overlap: int = 120,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in documents:
        chunks.extend(chunk_document(document, chunk_size=chunk_size, overlap=overlap))
    return chunks
