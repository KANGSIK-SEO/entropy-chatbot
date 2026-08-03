import base64
import json
import os
from typing import Literal

from openai import OpenAI
from pydantic import BaseModel, Field


RiskLevel = Literal["낮음", "보통", "높음", "판단 보류"]


class ArtworkMetadata(BaseModel):
    artist: str = Field(default="", max_length=120)
    title: str = Field(default="", max_length=200)
    year: str = Field(default="", max_length=40)
    medium: str = Field(default="", max_length=120)
    provenance: str = Field(default="", max_length=3000)


class EvidenceItem(BaseModel):
    category: str
    finding: str
    severity: Literal["정보", "주의", "위험"]
    next_step: str


class AnalysisReport(BaseModel):
    risk_level: RiskLevel
    risk_score: int = Field(ge=0, le=100)
    summary: str
    evidence: list[EvidenceItem]
    limitations: list[str]
    recommended_actions: list[str]
    model_used: str
    professional_review_required: bool = True


SYSTEM_INSTRUCTIONS = """
당신은 미술품 진위 판정을 확정하는 감정사가 아니라 위험 신호를 찾는 검증 보조자다.
사진과 사용자가 제공한 정보에서 직접 관찰 가능한 사실만 사용한다.
진품 또는 가품이라고 단정하지 말고, 불확실성과 누락된 증거를 분명히 적는다.
서명, 표면 질감, 붓질, 재료 주장, 제작 연도, 뒷면 표기, 보증서와 출처 기록의
일관성을 점검한다. 과학적 재료 검사나 전문가 감정이 필요한 부분을 구분한다.
반드시 요청된 JSON 형식만 반환한다.
""".strip()


def _preliminary_report(metadata: ArtworkMetadata, image_count: int) -> AnalysisReport:
    evidence: list[EvidenceItem] = []
    score = 25

    if image_count < 3:
        score += 20
        evidence.append(
            EvidenceItem(
                category="촬영 자료",
                finding="전체·서명·뒷면을 비교하기에 사진 수가 부족합니다.",
                severity="주의",
                next_step="전체, 서명 확대, 뒷면 사진을 각각 추가하세요.",
            )
        )
    if not metadata.provenance.strip():
        score += 25
        evidence.append(
            EvidenceItem(
                category="소장 이력",
                finding="구입처와 이전 소유자에 관한 출처 기록이 없습니다.",
                severity="위험",
                next_step="영수증, 보증서, 전시·경매 기록을 확보하세요.",
            )
        )
    if not metadata.year.strip() or not metadata.medium.strip():
        score += 15
        evidence.append(
            EvidenceItem(
                category="작품 정보",
                finding="제작 연도 또는 재료 정보가 빠져 시대·재료 일관성을 확인할 수 없습니다.",
                severity="주의",
                next_step="추정 제작 연도와 재료 정보를 확인하세요.",
            )
        )

    if not evidence:
        evidence.append(
            EvidenceItem(
                category="사전 점검",
                finding="기본 자료는 입력됐지만 API 키가 없어 시각 분석은 수행하지 않았습니다.",
                severity="정보",
                next_step="AI 시각 분석과 전문 감정을 이어서 진행하세요.",
            )
        )

    score = min(score, 90)
    level: RiskLevel = "높음" if score >= 70 else "보통" if score >= 40 else "판단 보류"
    return AnalysisReport(
        risk_level=level,
        risk_score=score,
        summary="입력 자료의 완전성을 기준으로 한 사전점검입니다. 작품 진위 판정이 아닙니다.",
        evidence=evidence,
        limitations=[
            "안료·캔버스·종이의 연대와 성분은 사진만으로 확인할 수 없습니다.",
            "작가의 검증된 기준 작품 데이터베이스와 대조하지 않았습니다.",
        ],
        recommended_actions=[
            "공인 감정 전문가에게 실물 검토를 의뢰하세요.",
            "필요하면 자외선·적외선 촬영과 재료 검사를 진행하세요.",
        ],
        model_used="preliminary-rules",
    )


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(cleaned)


def analyze_artwork(
    images: list[bytes], content_types: list[str], metadata: ArtworkMetadata
) -> AnalysisReport:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return _preliminary_report(metadata, len(images))

    model = os.getenv("OPENAI_MODEL", "gpt-5.6-sol")
    content: list[dict] = [
        {
            "type": "input_text",
            "text": (
                "작품 정보:\n"
                f"작가: {metadata.artist or '미상'}\n"
                f"작품명: {metadata.title or '미상'}\n"
                f"제작 연도: {metadata.year or '미상'}\n"
                f"재료: {metadata.medium or '미상'}\n"
                f"출처 기록: {metadata.provenance or '없음'}\n\n"
                "위험 점수는 증거 부족을 포함해 0~100으로 표시하라. "
                "JSON 키는 risk_level, risk_score, summary, evidence, limitations, "
                "recommended_actions, model_used, professional_review_required를 사용하라. "
                "evidence 항목은 category, finding, severity, next_step을 포함한다."
            ),
        }
    ]
    for image, content_type in zip(images, content_types, strict=True):
        encoded = base64.b64encode(image).decode("ascii")
        content.append(
            {
                "type": "input_image",
                "image_url": f"data:{content_type};base64,{encoded}",
                "detail": "original",
            }
        )

    response = OpenAI(api_key=api_key).responses.create(
        model=model,
        instructions=SYSTEM_INSTRUCTIONS,
        input=[{"role": "user", "content": content}],
    )
    payload = _extract_json(response.output_text)
    payload["model_used"] = model
    payload["professional_review_required"] = True
    return AnalysisReport.model_validate(payload)

