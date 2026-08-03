const form = document.querySelector("#artwork-form");
const imageInput = document.querySelector("#images");
const previews = document.querySelector("#previews");
const status = document.querySelector("#status");
const button = document.querySelector("#analyze");
const result = document.querySelector("#result");

function appendList(target, values) {
  target.replaceChildren();
  values.forEach((value) => {
    const item = document.createElement("li");
    item.textContent = value;
    target.appendChild(item);
  });
}

function renderReport(report) {
  document.querySelector("#risk-level").textContent = report.risk_level;
  document.querySelector("#risk-score").textContent = report.risk_score;
  document.querySelector("#risk-meter").style.width = `${report.risk_score}%`;
  document.querySelector("#summary").textContent = report.summary;
  document.querySelector("#model-used").textContent = `분석 방식: ${report.model_used}`;

  const evidence = document.querySelector("#evidence");
  evidence.replaceChildren();
  report.evidence.forEach((entry) => {
    const card = document.createElement("article");
    const heading = document.createElement("h4");
    const finding = document.createElement("p");
    const next = document.createElement("p");
    card.className = `evidence ${entry.severity}`;
    heading.textContent = `${entry.category} · ${entry.severity}`;
    finding.textContent = entry.finding;
    next.textContent = `다음 확인: ${entry.next_step}`;
    card.append(heading, finding, next);
    evidence.appendChild(card);
  });

  appendList(document.querySelector("#limitations"), report.limitations);
  appendList(document.querySelector("#actions"), report.recommended_actions);
  result.classList.remove("hidden");
  result.scrollIntoView({ behavior: "smooth", block: "start" });
}

imageInput.addEventListener("change", () => {
  previews.replaceChildren();
  [...imageInput.files].slice(0, 6).forEach((file) => {
    const image = document.createElement("img");
    image.src = URL.createObjectURL(file);
    image.alt = file.name;
    image.onload = () => URL.revokeObjectURL(image.src);
    previews.appendChild(image);
  });
  if (imageInput.files.length > 6) status.textContent = "사진은 최대 6장까지 선택할 수 있습니다.";
  else status.textContent = `${imageInput.files.length}장의 사진을 선택했습니다.`;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (imageInput.files.length < 1 || imageInput.files.length > 6) {
    status.textContent = "작품 사진을 1~6장 선택해 주세요.";
    return;
  }
  button.disabled = true;
  button.textContent = "자료를 살펴보는 중…";
  status.textContent = "사진과 작품 정보를 분석하고 있습니다.";
  result.classList.add("hidden");

  try {
    const response = await fetch("/api/artworks/analyze", { method: "POST", body: new FormData(form) });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "분석을 완료하지 못했습니다.");
    renderReport(payload);
    status.textContent = "분석이 완료됐습니다.";
  } catch (error) {
    status.textContent = error.message || "서버에 연결하지 못했습니다.";
  } finally {
    button.disabled = false;
    button.textContent = "위조 위험 점검하기";
  }
});

