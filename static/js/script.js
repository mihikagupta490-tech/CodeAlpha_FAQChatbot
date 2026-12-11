"use strict";

const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");
const welcomeSection = document.getElementById("welcomeSection");
const suggestions = document.getElementById("suggestions");
const categoryList = document.getElementById("categoryList");
const sidebar = document.getElementById("sidebar");
const sidebarOverlay = document.getElementById("sidebarOverlay");
const menuBtn = document.getElementById("menuBtn");
const faqModal = document.getElementById("faqModal");
const aboutModal = document.getElementById("aboutModal");

let allFaqs = [];
let isSending = false;

function escapeText(value) {
  return String(value);
}

function timeString() {
  return new Intl.DateTimeFormat([], { hour: "2-digit", minute: "2-digit" }).format(new Date());
}

function makeIcon(role) {
  const wrap = document.createElement("div");
  wrap.className = `message-avatar ${role}-avatar`;
  wrap.setAttribute("aria-hidden", "true");
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", role === "bot" ? "M12 3a7 7 0 0 0-7 7v4l-2 3h18l-2-3v-4a7 7 0 0 0-7-7Z M9 10h.01 M15 10h.01" : "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4 21a8 8 0 0 1 16 0");
  svg.appendChild(path);
  wrap.appendChild(svg);
  return wrap;
}

function appendMessage(role, text, options = {}) {
  const row = document.createElement("div");
  row.className = `message-row ${role}`;

  const avatar = makeIcon(role);
  const content = document.createElement("div");
  content.className = "message-content";

  if (role === "bot" && options.category) {
    const meta = document.createElement("div");
    meta.className = "answer-meta";
    const category = document.createElement("span");
    category.textContent = options.category;
    meta.appendChild(category);
    if (typeof options.score === "number") {
      const score = document.createElement("span");
      score.className = "confidence";
      score.textContent = `${Math.round(options.score * 100)}% match`;
      meta.appendChild(score);
    }
    content.appendChild(meta);
  }

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = escapeText(text);

  const time = document.createElement("time");
  time.textContent = timeString();
  time.className = "message-time";

  content.appendChild(bubble);
  content.appendChild(time);
  row.appendChild(avatar);
  row.appendChild(content);
  chatMessages.appendChild(row);
  scrollToLatest();
}

function showTyping() {
  const row = document.createElement("div");
  row.className = "message-row bot";
  row.id = "typingIndicator";
  const avatar = makeIcon("bot");
  const bubble = document.createElement("div");
  bubble.className = "typing-bubble";
  bubble.innerHTML = "<i></i><i></i><i></i>";
  row.appendChild(avatar);
  row.appendChild(bubble);
  chatMessages.appendChild(row);
  scrollToLatest();
}

function removeTyping() {
  document.getElementById("typingIndicator")?.remove();
}

function scrollToLatest() {
  chatMessages.scrollTo({ top: chatMessages.scrollHeight, behavior: "smooth" });
}

async function sendQuestion(question) {
  const cleaned = question.trim();
  if (!cleaned || isSending) return;

  isSending = true;
  sendBtn.disabled = true;
  questionInput.disabled = true;
  welcomeSection?.classList.add("compact");
  suggestions?.classList.add("hidden");
  appendMessage("user", cleaned);
  questionInput.value = "";
  showTyping();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: cleaned })
    });
    const payload = await response.json();
    removeTyping();
    if (!response.ok || !payload.success) throw new Error(payload.error || "Unable to process your question.");

    appendMessage("bot", payload.answer, {
      category: payload.category || (payload.matched ? "College Assistant" : "Suggestion"),
      score: payload.matched ? payload.similarity_score : undefined
    });
  } catch (error) {
    removeTyping();
    appendMessage("bot", error.message || "A network error occurred. Please try again.", { category: "Connection status" });
  } finally {
    isSending = false;
    sendBtn.disabled = false;
    questionInput.disabled = false;
    questionInput.focus();
  }
}

chatForm.addEventListener("submit", event => {
  event.preventEvent?.();
  event.preventDefault();
  sendQuestion(questionInput.value);
});

suggestions.addEventListener("click", event => {
  const card = event.target.closest("[data-question]");
  if (card) sendQuestion(card.dataset.question);
});

function clearConversation(showEmpty = true) {
  chatMessages.replaceChildren();
  if (showEmpty) {
    welcomeSection.classList.remove("compact");
    suggestions.classList.remove("hidden");
  }
  questionInput.value = "";
  questionInput.focus();
}

document.getElementById("clearChatBtn").addEventListener("click", () => clearConversation(true));
document.getElementById("newChatBtn").addEventListener("click", () => clearConversation(true));

function openSidebar() {
  sidebar.classList.add("open");
  sidebarOverlay.classList.add("visible");
  menuBtn.setAttribute("aria-expanded", "true");
}

function closeSidebar() {
  sidebar.classList.remove("open");
  sidebarOverlay.classList.remove("visible");
  menuBtn.setAttribute("aria-expanded", "false");
}

menuBtn.addEventListener("click", () => sidebar.classList.contains("open") ? closeSidebar() : openSidebar());
sidebarOverlay.addEventListener("click", closeSidebar);

async function loadCategories() {
  try {
    const [categoryResponse, faqResponse] = await Promise.all([fetch("/api/categories"), fetch("/api/faqs")]);
    const categoryPayload = await categoryResponse.json();
    const faqPayload = await faqResponse.json();
    if (!categoryPayload.success || !faqPayload.success) throw new Error("Unable to load FAQ library.");

    allFaqs = faqPayload.faqs;
    categoryList.replaceChildren();
    categoryPayload.categories.forEach(category => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "category-item";
      button.textContent = category;
      button.addEventListener("click", () => {
        openFaqCategory(category);
        closeSidebar();
      });
      categoryList.appendChild(button);
    });
  } catch (error) {
    categoryList.textContent = "FAQ library unavailable";
  }
}

function openFaqCategory(category) {
  document.getElementById("modalEyebrow").textContent = "FAQ Category";
  document.getElementById("modalTitle").textContent = category;
  const content = document.getElementById("modalContent");
  content.replaceChildren();

  const faqs = allFaqs.filter(faq => faq.category === category);
  if (!faqs.length) {
    const empty = document.createElement("p");
    empty.textContent = "No questions found in this category.";
    content.appendChild(empty);
  }

  faqs.forEach(faq => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "faq-list-item";
    const title = document.createElement("strong");
    title.textContent = faq.question;
    const arrow = document.createElement("span");
    arrow.textContent = "→";
    button.appendChild(title);
    button.appendChild(arrow);
    button.addEventListener("click", () => {
      faqModal.hidden = true;
      sendQuestion(faq.question);
    });
    content.appendChild(button);
  });

  faqModal.hidden = false;
}

function closeModal(modal) {
  modal.hidden = true;
}

document.getElementById("closeModal").addEventListener("click", () => closeModal(faqModal));
document.getElementById("closeAboutModal").addEventListener("click", () => closeModal(aboutModal));
document.getElementById("aboutBtn").addEventListener("click", () => { aboutModal.hidden = false; closeSidebar(); });
faqModal.addEventListener("click", event => { if (event.target === faqModal) closeModal(faqModal); });
aboutModal.addEventListener("click", event => { if (event.target === aboutModal) closeModal(aboutModal); });

document.getElementById("toggleCategories").addEventListener("click", event => {
  const collapsed = categoryList.classList.toggle("collapsed");
  event.currentTarget.textContent = collapsed ? "+" : "−";
});

document.addEventListener("keydown", event => {
  if (event.key === "Escape") {
    closeModal(faqModal);
    closeModal(aboutModal);
    closeSidebar();
  }
});

loadCategories();
