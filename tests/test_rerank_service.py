from datetime import date

import rerank_service


def test_rerank_maps_api_order_to_course_deadline_context(monkeypatch):
    courses = (
        rerank_service.Course("reporting", "Educator reporting", "Progress reports", "weekly", date(2026, 11, 30)),
        rerank_service.Course("api", "Rerank API Python", "Cross encoder search", "self-paced", date(2026, 11, 2)),
    )
    captured = {}

    def fake_post(payload):
        captured.update(payload)
        return {"results": [{"index": 1, "relevance_score": 0.91}, {"index": 0, "relevance_score": 0.22}]}

    monkeypatch.setattr(rerank_service, "_post_rerank", fake_post)
    result = rerank_service.rerank_courses(rerank_service.RerankRequest("python rerank api", courses))

    assert [item.course.course_id for item in result] == ["api", "reporting"]
    assert captured["model"] == "auto"
    assert captured["vendor"] == "cohere"
