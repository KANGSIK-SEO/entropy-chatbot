const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const button = document.querySelector("#send");
const clearButton = document.querySelector("#clear");

function addMessage(text, kind) {
  const item = document.createElement("div");
  item.className = `message ${kind}`;
  item.textContent = text;
  messages.appendChild(item);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addMessage(message, "user");
  input.value = "";
  button.disabled = true;
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await response.json();
    addMessage(response.ok ? data.answer : data.detail, "bot");
  } catch {
    addMessage("서버에 연결하지 못했습니다.", "bot");
  } finally {
    button.disabled = false;
    input.focus();
  }
});

clearButton.addEventListener("click", () => {
  messages.replaceChildren();
  input.focus();
});
