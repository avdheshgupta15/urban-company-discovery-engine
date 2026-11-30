import os
import time

from pathlib import Path
from functools import lru_cache

from cloud_engine.knowledge import CloudKnowledgeBase
from cloud_engine.answer_service import CloudAnswerService


SESSION_QUERY_LIMIT = 20

MIN_QUERY_INTERVAL_SECONDS = 5


@lru_cache(maxsize=1)
def get_cloud_knowledge():

    path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "cloud_knowledge_v8.json"
    )

    return CloudKnowledgeBase(path)


@lru_cache(maxsize=2)
def get_cloud_service(pool):

    if pool not in {"development", "public"}:

        raise ValueError("Invalid cloud budget pool")

    return CloudAnswerService(
        kb=get_cloud_knowledge(),
        pool=pool
    )


def cloud_respond(question, history, session):

    if os.environ.get(
        "UC_DISCOVERY_AI_MODE"
    ) != "cloud_v8":

        return "Cloud Discovery AI is not enabled."

    pool = os.environ.get(
        "UC_CLOUD_BUDGET_POOL",
        "public"
    )

    if pool not in {"development", "public"}:

        return "Cloud budget configuration is unavailable."

    # Screen input before paid processing.

    service = get_cloud_service(pool)

    try:

        question = service.planner.screen_question(
            question
        )

    except (ValueError, PermissionError):

        return (
            "Please ask a non-sensitive research "
            "question without personal information "
            "or private records."
        )

    count = session.get(
        "cloud_discovery_query_count", 0
    )

    if count >= SESSION_QUERY_LIMIT:

        return (
            "You have reached the 20-question "
            "limit for this session. "
            "You can continue exploring the dashboard."
        )

    now = time.monotonic()

    last = session.get(
        "cloud_discovery_last_query", 0.0
    )

    if last and (
        now - last < MIN_QUERY_INTERVAL_SECONDS
    ):

        return (
            "Please allow at least five seconds "
            "between research questions."
        )

    # Count the attempt even if external processing
    # subsequently fails.

    session["cloud_discovery_query_count"] = (
        count + 1
    )

    session["cloud_discovery_last_query"] = now

    answer = service.respond(
        question,
        history=history
    )

    return answer
