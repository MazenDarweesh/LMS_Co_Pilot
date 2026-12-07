import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from google.genai import errors as genai_errors

from src.services.lms_bridge.lesson_content_service import LessonContentService


def _make_qdrant_chunks(count: int = 2):
    return (
        [
            SimpleNamespace(payload={"start_time": i * 60, "text_msa": f"شرح الجزء رقم {i + 1} من الدرس."})
            for i in range(count)
        ],
        None,
    )


def _summary_response():
    payload = {
        "lesson_id": "ignored",
        "overview": "ملخص عام للدرس.",
        "topics": [{"title": "المحور الأول", "points": ["نقطة 1", "نقطة 2"]}],
    }
    return SimpleNamespace(text=json.dumps(payload, ensure_ascii=False), usage_metadata=None)


def _quiz_response():
    payload = {
        "lesson_id": "ignored",
        "questions": [
            {
                "id": 1,
                "question": "ما هي الخطوة الأولى؟",
                "options": [
                    {"id": "a", "text": "الخيار الأول"},
                    {"id": "b", "text": "الخيار الثاني"},
                    {"id": "c", "text": "الخيار الثالث"},
                    {"id": "d", "text": "الخيار الرابع"},
                ],
                "correct_answer_id": "a",
                "explanation": "لأنها البداية الصحيحة.",
            }
        ],
    }
    return SimpleNamespace(text=json.dumps(payload, ensure_ascii=False), usage_metadata=None)


def _build_service_with_mock_client(mock_generate: MagicMock) -> LessonContentService:
    with patch("src.services.lms_bridge.lesson_content_service.genai.Client") as client_cls:
        client_cls.return_value.models.generate_content = mock_generate
        return LessonContentService()


def _mock_qdrant_service(count: int = 2):
    mock_client = SimpleNamespace(scroll=AsyncMock(return_value=_make_qdrant_chunks(count)))
    return SimpleNamespace(client=mock_client)


@pytest.mark.asyncio
async def test_generate_summary_retries_on_503_and_succeeds():
    err_503 = genai_errors.ServerError(
        503,
        {"error": {"code": 503, "message": "This model is currently experiencing high demand.", "status": "UNAVAILABLE"}},
    )
    mock_generate = MagicMock(side_effect=[err_503, err_503, _summary_response()])
    svc = _build_service_with_mock_client(mock_generate)
    lesson_id = "e2a8cf6e-ab65-4936-916f-20bd55853892"

    with (
        patch("src.services.lms_bridge.lesson_content_service.qdrant_service", _mock_qdrant_service(2)),
        patch("src.services.lms_bridge.lesson_content_service.asyncio.sleep", new=AsyncMock()) as mock_sleep,
    ):
        result = await svc.generate_summary(lesson_id)

    assert result.lesson_id == lesson_id
    assert len(result.topics) == 1
    assert mock_generate.call_count == 3
    assert mock_sleep.call_count == 2


@pytest.mark.asyncio
async def test_generate_quiz_retries_on_429_and_succeeds():
    err_429 = genai_errors.ClientError(
        429,
        {"error": {"code": 429, "message": "Quota exceeded", "status": "RESOURCE_EXHAUSTED"}},
    )
    mock_generate = MagicMock(side_effect=[err_429, _quiz_response()])
    svc = _build_service_with_mock_client(mock_generate)
    lesson_id = "lesson-quiz-1"

    with (
        patch("src.services.lms_bridge.lesson_content_service.qdrant_service", _mock_qdrant_service(2)),
        patch("src.services.lms_bridge.lesson_content_service.asyncio.sleep", new=AsyncMock()) as mock_sleep,
    ):
        result = await svc.generate_quiz(lesson_id, num_questions=1)

    assert result.lesson_id == lesson_id
    assert len(result.questions) == 1
    assert mock_generate.call_count == 2
    assert mock_sleep.call_count == 1


@pytest.mark.asyncio
async def test_generate_summary_fails_fast_on_400():
    err_400 = genai_errors.ClientError(
        400,
        {"error": {"code": 400, "message": "Invalid argument", "status": "INVALID_ARGUMENT"}},
    )
    mock_generate = MagicMock(side_effect=err_400)
    svc = _build_service_with_mock_client(mock_generate)

    with (
        patch("src.services.lms_bridge.lesson_content_service.qdrant_service", _mock_qdrant_service(2)),
        patch("src.services.lms_bridge.lesson_content_service.asyncio.sleep", new=AsyncMock()) as mock_sleep,
    ):
        with pytest.raises(genai_errors.ClientError):
            await svc.generate_summary("lesson-400")

    assert mock_generate.call_count == 1
    assert mock_sleep.call_count == 0


@pytest.mark.asyncio
async def test_generate_summary_raises_after_exhausting_retries():
    err_503 = genai_errors.ServerError(
        503,
        {"error": {"code": 503, "message": "UNAVAILABLE", "status": "UNAVAILABLE"}},
    )
    mock_generate = MagicMock(side_effect=err_503)
    svc = _build_service_with_mock_client(mock_generate)

    with (
        patch("src.services.lms_bridge.lesson_content_service.qdrant_service", _mock_qdrant_service(2)),
        patch("src.services.lms_bridge.lesson_content_service.asyncio.sleep", new=AsyncMock()) as mock_sleep,
    ):
        with pytest.raises(genai_errors.ServerError):
            await svc.generate_summary("lesson-exhaust")

    assert mock_generate.call_count == 4
    assert mock_sleep.call_count == 3
