import os

from openai import OpenAI


def create_answer(message: str) -> str:
    """API 키가 있으면 AI 답변, 없으면 안전한 연습 답변을 만든다."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return f"연습 답변입니다. 말씀하신 내용은 ‘{message}’입니다."

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        instructions="친절하고 쉬운 한국어로 짧게 답하세요.",
        input=message,
    )
    return response.output_text

