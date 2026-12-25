(function () {
  const cards = window.QR_CARDS || [];
  const answerUrl = window.QR_ANSWER_URL;

  let currentIndex = 0;
  let initialChoice = null; // "remember" (помню) | "forgot" (не помню)
  let rememberedCount = 0;

  const deckLabel = document.getElementById("qrDeckLabel");
  const progressText = document.getElementById("qrProgressText");
  const progressBar = document.getElementById("qrProgressBar");
  const categoryEl = document.getElementById("qrCategory");
  const wordEl = document.getElementById("qrWord");
  const step1 = document.getElementById("qrStep1");
  const step2 = document.getElementById("qrStep2");
  const translationEl = document.getElementById("qrTranslation");
  const exampleEl = document.getElementById("qrExample");
  const btnForgot = document.getElementById("btnForgot");
  const btnRemember = document.getElementById("btnRemember");
  const btnMistake = document.getElementById("btnMistake");
  const btnNext = document.getElementById("btnNext");
  const quickArea = document.getElementById("quickArea");
  const doneArea = document.getElementById("qrDoneArea");
  const doneStats = document.getElementById("qrDoneStats");

  function renderCard() {
    if (currentIndex >= cards.length) {
      quickArea.classList.add("d-none");
      doneArea.classList.remove("d-none");
      doneStats.textContent = `Повторено слов: ${cards.length}. Подтверждено «Помню»: ${rememberedCount}.`;
      return;
    }

    const card = cards[currentIndex];
    initialChoice = null;

    deckLabel.textContent = card.deck_name;
    progressText.textContent = `${currentIndex + 1} / ${cards.length}`;
    progressBar.style.width = `${Math.round((currentIndex / cards.length) * 100)}%`;
    categoryEl.textContent = card.category;
    wordEl.textContent = card.word;

    step1.classList.remove("d-none");
    step2.classList.add("d-none");
    btnMistake.classList.add("d-none");
  }

  function showStep2(choice) {
    const card = cards[currentIndex];
    initialChoice = choice;

    translationEl.textContent = card.translation;
    exampleEl.textContent = card.example || "";

    step1.classList.add("d-none");
    step2.classList.remove("d-none");
    btnMistake.classList.toggle("d-none", choice !== "remember");
  }

  function submitAndAdvance(quality) {
    const card = cards[currentIndex];
    if (quality >= 3) {
      rememberedCount += 1;
    }

    btnNext.disabled = true;
    btnMistake.disabled = true;

    fetch(answerUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word_id: card.id, quality: quality }),
    })
      .catch((err) => console.error("Ошибка сохранения ответа:", err))
      .finally(() => {
        btnNext.disabled = false;
        btnMistake.disabled = false;
        currentIndex += 1;
        renderCard();
      });
  }

  btnRemember.addEventListener("click", () => showStep2("remember"));
  btnForgot.addEventListener("click", () => showStep2("forgot"));

  btnNext.addEventListener("click", () => {
    const quality = initialChoice === "remember" ? 4 : 1;
    submitAndAdvance(quality);
  });

  btnMistake.addEventListener("click", () => {
    submitAndAdvance(1);
  });

  renderCard();
})();
