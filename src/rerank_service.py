"""Typed course-result reranking service."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    """A business response returned by the API envelope."""

    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected: {code}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class Course:
    course_id: str
    title: str
    summary: str
    delivery: str
    deadline: date

    def candidate_text(self) -> str:
        return f"{self.title}. {self.summary}. Delivery: {self.delivery}. Deadline: {self.deadline.isoformat()}"


@dataclass(frozen=True)
class RerankRequest:
    query: str
    courses: tuple[Course, ...]
    top_k: int = 3


@dataclass(frozen=True)
class RankedCourse:
    course: Course
    relevance: float


def _post_rerank(payload: dict[str, Any], opener: Callable[..., Any] = urlopen) -> dict[str, Any]:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    body = json.dumps(payload).encode("utf-8")
    request = Request(
        "https://api.infrai.cc/v1/ai/rerank",
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    for attempt in range(3):
        try:
            with opener(request) as response:
                status = response.status
                retry_after_header = response.headers.get("Retry-After")
                envelope = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            status = exc.code
            retry_after_header = exc.headers.get("Retry-After")
            envelope = json.loads(exc.read().decode("utf-8"))
        except URLError:
            raise
        if status == 429 and attempt < 2:
            retry_after = retry_after_header or envelope.get("metadata", {}).get("retry_after", 0)
            time.sleep(float(retry_after) if retry_after else 2**attempt)
            continue
        if not envelope.get("ok"):
            error = envelope.get("error", {})
            raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
        return envelope["data"]
    raise RuntimeError("rerank request did not complete")


def rerank_courses(request: RerankRequest) -> list[RankedCourse]:
    if not request.courses:
        return []
    payload = {
        "query": request.query,
        "candidates": [course.candidate_text() for course in request.courses],
        "top_k": min(request.top_k, len(request.courses)),
        "model": "auto",
        "vendor": "cohere",
    }
    result = _post_rerank(payload)
    rows = result.get("results", result if isinstance(result, list) else [])
    ranked: list[RankedCourse] = []
    for row in rows:
        index = int(row["index"])
        ranked.append(RankedCourse(request.courses[index], float(row.get("relevance_score", 0))))
    return ranked


def deadline_label(course: Course, today: date) -> str:
    days = (course.deadline - today).days
    return "due soon" if 0 <= days <= 14 else "scheduled"
