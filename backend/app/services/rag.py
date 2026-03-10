from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from io import BytesIO
import re
from typing import Any
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from pypdf import PdfReader

from app.core.config import settings


@dataclass(frozen=True)
class RegulatorySource:
    name: str
    landing_url: str
    allowed_domains: tuple[str, ...]
    trigger_terms: tuple[str, ...]


class _LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        for key, value in attrs:
            if key.lower() == "href" and value:
                self.links.append(value)


class RagService:
    def __init__(self) -> None:
        self._sources = (
            RegulatorySource(
                name="Income Tax India",
                landing_url="https://incometaxindia.gov.in/Pages/acts/index.aspx",
                allowed_domains=("incometaxindia.gov.in",),
                trigger_terms=(
                    "tax",
                    "income tax",
                    "itr",
                    "tds",
                    "return filing",
                    "tax act",
                    "tax section",
                ),
            ),
            RegulatorySource(
                name="ICAI Ind AS",
                landing_url="https://www.icai.org/post/indian-accounting-standards-indas",
                allowed_domains=("www.icai.org", "icai.org"),
                trigger_terms=(
                    "ind as",
                    "indas",
                    "ind-as",
                    "accounting standard",
                    "indian accounting standards",
                    "icai standard",
                    "ifrs convergence",
                ),
            ),
        )

    def retrieve_context(self, course_id: int, lesson_id: int, prompt: str) -> dict[str, Any]:
        context = self._retrieve_internal_context(course_id=course_id, lesson_id=lesson_id, prompt=prompt)
        context["external_sources"] = self._retrieve_external_context(prompt=prompt)
        return context

    def _retrieve_internal_context(self, course_id: int, lesson_id: int, prompt: str) -> dict[str, Any]:
        keywords = [token.strip(".,!?") for token in prompt.lower().split() if len(token) > 4]
        return {
            "course_id": course_id,
            "lesson_id": lesson_id,
            "matched_keywords": keywords[:8],
            "snippets": [
                "Remember to explain trade-offs and assumptions.",
                "Use context from lesson examples before introducing new abstractions.",
            ],
        }

    def _retrieve_external_context(self, prompt: str) -> list[dict[str, Any]]:
        if not settings.regulatory_search_enabled:
            return []

        sources = self._select_sources(prompt)
        if not sources:
            return []

        prompt_tokens = self._tokens(prompt)
        results: list[dict[str, Any]] = []
        for source in sources:
            documents = self._search_source(source=source, prompt_tokens=prompt_tokens)
            results.append(
                {
                    "source": source.name,
                    "landing_page": source.landing_url,
                    "documents": documents,
                    "fetched_at_utc": datetime.now(UTC).isoformat(),
                }
            )
        return results

    def _select_sources(self, prompt: str) -> list[RegulatorySource]:
        text = prompt.lower()
        selected: list[RegulatorySource] = []
        for source in self._sources:
            if any(term in text for term in source.trigger_terms):
                selected.append(source)
        return selected

    def _search_source(self, source: RegulatorySource, prompt_tokens: set[str]) -> list[dict[str, Any]]:
        seed_links = self._collect_source_links(source)
        pdf_links = [link for link in seed_links if link.lower().endswith(".pdf")]
        documents: list[dict[str, Any]] = []
        for link in pdf_links[: settings.regulatory_max_pdfs]:
            text = self._extract_pdf_text(link)
            if not text:
                continue
            snippet, score = self._best_snippet(text=text, prompt_tokens=prompt_tokens)
            if not snippet:
                continue
            documents.append({"url": link, "score": score, "snippet": snippet})

        documents.sort(key=lambda item: item["score"], reverse=True)
        return documents[: settings.regulatory_max_documents]

    def _collect_source_links(self, source: RegulatorySource) -> list[str]:
        html = self._fetch_text(source.landing_url)
        if not html:
            return []
        parser = _LinkParser()
        parser.feed(html)
        absolute_links = []
        for href in parser.links:
            if href.startswith("#"):
                continue
            full_url = urljoin(source.landing_url, href)
            parsed = urlparse(full_url)
            if parsed.scheme not in {"http", "https"}:
                continue
            if parsed.netloc.lower() not in source.allowed_domains:
                continue
            absolute_links.append(full_url)
        # Keep ordering stable while removing duplicates.
        return list(dict.fromkeys(absolute_links))

    def _extract_pdf_text(self, url: str) -> str:
        pdf_bytes = self._fetch_bytes(url)
        if not pdf_bytes:
            return ""
        try:
            reader = PdfReader(BytesIO(pdf_bytes))
            lines: list[str] = []
            for page in reader.pages[: settings.regulatory_pdf_pages]:
                lines.append(page.extract_text() or "")
            return "\n".join(lines)
        except Exception:
            return ""

    def _best_snippet(self, text: str, prompt_tokens: set[str]) -> tuple[str, int]:
        best_score = 0
        best_line = ""
        for raw_line in text.splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()
            if len(line) < 40:
                continue
            line_tokens = self._tokens(line)
            if not line_tokens:
                continue
            score = len(prompt_tokens & line_tokens)
            if score > best_score:
                best_score = score
                best_line = line
        if not best_line:
            return "", 0
        return best_line[:420], best_score

    def _tokens(self, text: str) -> set[str]:
        return {token for token in re.findall(r"[a-zA-Z]{4,}", text.lower())}

    def _fetch_text(self, url: str) -> str:
        body = self._fetch_bytes(url)
        if not body:
            return ""
        try:
            return body.decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def _fetch_bytes(self, url: str) -> bytes:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; NextGenLMSBot/1.0)"})
        try:
            with urlopen(request, timeout=settings.regulatory_fetch_timeout_seconds) as response:
                return response.read()
        except Exception:
            return b""


rag_service = RagService()
