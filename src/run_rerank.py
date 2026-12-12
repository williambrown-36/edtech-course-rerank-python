"""Runnable example for an educator-facing course search."""

from datetime import date

from rerank_service import Course, RerankRequest, deadline_label, rerank_courses


def main() -> None:
    courses = (
        Course("python-api", "Python Rerank APIs", "Cross encoder ranking for search services", "self-paced", date(2026, 11, 3)),
        Course("teaching-data", "Teaching with Learning Data", "Reports and learner progress for educators", "weekly cohort", date(2026, 12, 12)),
        Course("search-design", "Search Design Basics", "Information retrieval and evaluation", "live workshop", date(2026, 11, 28)),
    )
    request = RerankRequest("rerank api python for an edtech search", courses)
    for item in rerank_courses(request):
        print(f"{item.course.course_id}: {item.relevance:.3f} ({deadline_label(item.course, date(2026, 10, 24))})")


if __name__ == "__main__":
    main()
