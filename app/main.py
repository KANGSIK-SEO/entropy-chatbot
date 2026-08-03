from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.artwork import AnalysisReport, ArtworkMetadata, analyze_artwork
from app.chatbot import create_answer

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

app = FastAPI(title="세 사람이 만드는 챗봇")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGES = 6
MAX_IMAGE_BYTES = 10 * 1024 * 1024


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/artworks/analyze", response_model=AnalysisReport)
async def analyze_uploaded_artwork(
    images: list[UploadFile] = File(...),
    artist: str = Form(default="", max_length=120),
    title: str = Form(default="", max_length=200),
    year: str = Form(default="", max_length=40),
    medium: str = Form(default="", max_length=120),
    provenance: str = Form(default="", max_length=3000),
) -> AnalysisReport:
    if not 1 <= len(images) <= MAX_IMAGES:
        raise HTTPException(status_code=400, detail="작품 사진을 1~6장 올려주세요.")

    image_bytes: list[bytes] = []
    content_types: list[str] = []
    for upload in images:
        content_type = upload.content_type or ""
        if content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=415,
                detail="JPEG, PNG 또는 WEBP 사진만 사용할 수 있습니다.",
            )
        data = await upload.read(MAX_IMAGE_BYTES + 1)
        if len(data) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=413, detail="사진 한 장은 10MB 이하여야 합니다.")
        if not data:
            raise HTTPException(status_code=400, detail="비어 있는 사진은 사용할 수 없습니다.")
        image_bytes.append(data)
        content_types.append(content_type)

    metadata = ArtworkMetadata(
        artist=artist,
        title=title,
        year=year,
        medium=medium,
        provenance=provenance,
    )
    try:
        return await run_in_threadpool(
            analyze_artwork, image_bytes, content_types, metadata
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="작품 분석을 완료하지 못했습니다. 잠시 후 다시 시도하세요.",
        ) from exc


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        return ChatResponse(answer=create_answer(request.message))
    except Exception as exc:
        raise HTTPException(status_code=502, detail="AI 답변을 받지 못했습니다.") from exc
