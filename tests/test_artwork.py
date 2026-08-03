from app.artwork import ArtworkMetadata, analyze_artwork


def test_preliminary_report_flags_missing_evidence(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    report = analyze_artwork(
        [b"image"], ["image/jpeg"], ArtworkMetadata(artist="테스트 작가")
    )
    assert report.model_used == "preliminary-rules"
    assert report.professional_review_required is True
    assert report.risk_score >= 40
    assert any(item.category == "소장 이력" for item in report.evidence)


def test_preliminary_report_accepts_complete_metadata(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    report = analyze_artwork(
        [b"front", b"signature", b"back"],
        ["image/jpeg", "image/jpeg", "image/jpeg"],
        ArtworkMetadata(
            artist="테스트 작가",
            title="풍경",
            year="1998",
            medium="캔버스에 유채",
            provenance="1999년 화랑 구입 영수증 보유",
        ),
    )
    assert report.risk_score < 40
    assert "진위 판정" in report.summary
