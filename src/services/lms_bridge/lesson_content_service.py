import asyncio
import json
import random
import time
import structlog
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from qdrant_client.models import Filter, FieldCondition, MatchValue

from src.core.config import settings
from src.core.prompts import QUIZ_GENERATION_PROMPT, SUMMARY_GENERATION_PROMPT
from src.models.schemas import GeneratedQuiz, GeneratedSummary
from src.services.cognitive_search.qdrant_service import qdrant_service
from src.core.metrics import record_content_generation_duration, record_token_usage

logger = structlog.get_logger()

_TRANSIENT_GEMINI_MARKERS = (
    "503",
    "unavailable",
    "429",
    "resource_exhausted",
    "high demand",
    "overloaded",
    "deadline_exceeded",
)


def _is_transient_gemini_error(exc: BaseException) -> bool:
    """Return True when a Gemini API exception is transient and safe to retry."""
    if isinstance(exc, genai_errors.ServerError):
        return True
    if isinstance(exc, genai_errors.ClientError) and getattr(exc, "code", None) in (408, 429):
        return True
    msg = str(exc).lower()
    return any(marker in msg for marker in _TRANSIENT_GEMINI_MARKERS)


# Assuming a simple dependency initialization, typical for FastAPI services.
class LessonContentService:
    def __init__(self):
        self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def _generate_content_with_retry(
        self,
        *,
        prompt: str,
        config: types.GenerateContentConfig,
        operation: str,
        lesson_id: str,
        max_attempts: int = 4,
        base_delay: float = 1.5,
    ):
        """Call Gemini generate_content with exponential backoff on transient 503/429 spikes."""
        for attempt in range(1, max_attempts + 1):
            try:
                return await asyncio.to_thread(
                    self._gemini_client.models.generate_content,
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=config,
                )
            except Exception as exc:
                if _is_transient_gemini_error(exc) and attempt < max_attempts:
                    delay = base_delay * (2 ** (attempt - 1)) + random.uniform(0.0, 0.5)
                    logger.warning(
                        "Transient Gemini error during content generation; retrying",
                        operation=operation,
                        lesson_id=lesson_id,
                        attempt=attempt,
                        max_attempts=max_attempts,
                        delay_seconds=round(delay, 2),
                        error=str(exc),
                    )
                    await asyncio.sleep(delay)
                    continue
                raise

    async def generate_quiz(self, lesson_id: str, num_questions: int = 5) -> GeneratedQuiz:
        """
        توليد اختبار (Quiz) مقسم زمنياً لضمان تغطية الدرس بالكامل (Anti-Clustering).
        """
        t0 = time.time()
        logger.info("Generating Quiz", lesson_id=lesson_id, num_questions=num_questions)
        
        lesson_filter = Filter(
            should=[
                FieldCondition(key="lesson_id", match=MatchValue(value=lesson_id)),
                FieldCondition(key="lesson_ids", match=MatchValue(value=lesson_id)),
            ]
        )
        
        # جلب أكبر عدد ممكن لضمان التغطية، ثم ترتيبهم برمجياً
        records = await qdrant_service.client.scroll(
            collection_name=settings.QDRANT_COLLECTION,
            scroll_filter=lesson_filter,
            limit=50,
            with_payload=True
        )
        
        chunks = records[0]
        if not chunks:
            raise ValueError(f"لا يوجد محتوى مسجل للدرس {lesson_id}")
            
        # ترتيب الـ chunks حسب وقت البداية
        chunks = sorted(chunks, key=lambda x: x.payload.get("start_time", 0))
        
        # تكيف عدد الأسئلة المطلوبة مع عدد الـ chunks المتاحة (في حال كان الدرس قصيراً)
        target_num_questions = min(num_questions, len(chunks))
        if target_num_questions < 1:
            raise ValueError(f"لا يوجد محتوى متاح لتوليد أسئلة للدرس {lesson_id}")
        num_questions = target_num_questions
        
        # أخذ أفضل 20 chunk (أو أقل إذا كان الدرس قصيراً)
        chunks = chunks[:20]
        
        # 2. تجميع النص في مجموعات
        chunk_texts = [f"[{i+1}] {c.payload.get('text_msa', '')}" for i, c in enumerate(chunks)]
        context_str = "\n".join(chunk_texts)
        
        # 3. بناء الـ Prompt
        prompt = QUIZ_GENERATION_PROMPT.format(
            num_groups=num_questions,
            chunked_context=context_str
        )
        
        # 4. الاستدعاء عبر asyncio.to_thread مع إعادة المحاولة التلقائية عند 503/429
        response = await self._generate_content_with_retry(
            prompt=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.3, # درجة حرارة منخفضة لضمان الدقة
                response_schema=GeneratedQuiz.model_json_schema()
            ),
            operation="quiz",
            lesson_id=lesson_id,
        )
        
        try:
            quiz_data = json.loads(response.text)
            # دمج lesson_id مع النتيجة
            quiz_data["lesson_id"] = lesson_id
            duration = round(time.time() - t0, 3)
            record_content_generation_duration("quiz", "generate", duration)
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                record_token_usage(
                    prompt_tokens=getattr(response.usage_metadata, "prompt_token_count", 0) or 0,
                    completion_tokens=getattr(response.usage_metadata, "candidates_token_count", 0) or 0,
                    total_tokens=getattr(response.usage_metadata, "total_token_count", 0) or 0,
                )
            logger.info("Quiz generated successfully 🎯", lesson_id=lesson_id, duration_seconds=duration, questions_count=len(quiz_data.get("questions", [])))
            return GeneratedQuiz(**quiz_data)
        except Exception as e:
            logger.error("Failed to parse Quiz JSON", error=str(e), response_text=response.text)
            raise ValueError("فشل في استخراج الاختبار من رد الذكاء الاصطناعي")

    async def generate_summary(self, lesson_id: str) -> GeneratedSummary:
        """
        توليد ملخص باستخدام تقنية Pyramid Summarization لمنع تركيز النماذج على الأطراف فقط.
        """
        t0 = time.time()
        logger.info("Generating Summary", lesson_id=lesson_id)
        
        lesson_filter = Filter(
            should=[
                FieldCondition(key="lesson_id", match=MatchValue(value=lesson_id)),
                FieldCondition(key="lesson_ids", match=MatchValue(value=lesson_id)),
            ]
        )
        
        records = await qdrant_service.client.scroll(
            collection_name=settings.QDRANT_COLLECTION,
            scroll_filter=lesson_filter,
            limit=15,
            with_payload=True
        )
        
        chunks = records[0]
        if not chunks:
            raise ValueError(f"لا يوجد محتوى مسجل للدرس {lesson_id}")
        
        # حد أدنى للملخص: chunk واحد على الأقل، مع تكييف عدد المواضيع حسب طول المحتوى
        MIN_CHUNKS_FOR_SUMMARY = 1
        if len(chunks) < MIN_CHUNKS_FOR_SUMMARY:
            raise ValueError(
                f"محتوى الدرس '{lesson_id}' غير كافٍ لتوليد ملخص. "
                f"لا يوجد أي محتوى مسجل للدرس في قاعدة البيانات."
            )
            
        chunk_texts = [f"- {c.payload.get('text_msa', '')}" for c in chunks]
        context_str = "\n".join(chunk_texts)
        
        # تكييف عدد المواضيع ديناميكياً: الدروس القصيرة (1-2 chunks) يُولد لها 1-2 موضوع، والدروس الكاملة 3 مواضيع
        num_topics = min(3, max(1, len(chunks)))
        
        prompt = SUMMARY_GENERATION_PROMPT.format(
            num_topics=num_topics,
            context_chunks=context_str
        )
        
        response = await self._generate_content_with_retry(
            prompt=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.4,
                response_schema=GeneratedSummary.model_json_schema()
            ),
            operation="summary",
            lesson_id=lesson_id,
        )
        
        try:
            summary_data = json.loads(response.text)
            summary_data["lesson_id"] = lesson_id
            duration = round(time.time() - t0, 3)
            record_content_generation_duration("summary", "generate", duration)
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                record_token_usage(
                    prompt_tokens=getattr(response.usage_metadata, "prompt_token_count", 0) or 0,
                    completion_tokens=getattr(response.usage_metadata, "candidates_token_count", 0) or 0,
                    total_tokens=getattr(response.usage_metadata, "total_token_count", 0) or 0,
                )
            logger.info("Summary generated successfully 📝", lesson_id=lesson_id, duration_seconds=duration, topics_count=len(summary_data.get("topics", [])))
            return GeneratedSummary(**summary_data)
        except Exception as e:
            logger.error("Failed to parse Summary JSON", error=str(e), response_text=response.text)
            raise ValueError("فشل في استخراج الملخص من رد الذكاء الاصطناعي")

lesson_content_service = LessonContentService()
