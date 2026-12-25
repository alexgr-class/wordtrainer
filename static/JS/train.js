(function () {
  const cards = window.TRAIN_CARDS || [];
  const answerUrl = window.TRAIN_ANSWER_URL;

  let currentIndex = 0;
  let usedHint = false;
  let attempts = 0;
  let finishedCard = false;
  let correctCount = 0;

  const deckLabel = document.getElementById("deckLabel");
  const progressText = document.getElementById("progressText");
  const progressBar = document.getElementById("progressBar");
  const wordCategory = document.getElementById("wordCategory");
  const wordText = document.getElementById("wordText");
  const optionsGrid = document.getElementById("optionsGrid");
  const hintContainer = document.getElementById("hintContainer");
  const hintBtn = document.getElementById("hintBtn");
  const feedbackBox = document.getElementById("feedbackBox");
  const feedbackStatus = document.getElementById("feedbackStatus");
  const feedbackTranslation = document.getElementById("feedbackTranslation");
  const feedbackExample = document.getElementById("feedbackExample");
  const nextBtn = document.getElementById("nextBtn");
  const sessionArea = document.getElementById("sessionArea");
  const doneArea = document.getElementById("doneArea");
  const doneStats = document.getElementById("doneStats");

  function renderCard() {
    if (currentIndex >= cards.length) {
      sessionArea.classList.add("d-none");
      doneArea.classList.remove("d-none");
      doneStats.textContent = `Пройдено слов: ${cards.length}. Верных ответов: ${correctCount}.`;
      return;
    }

    const card = cards[currentIndex];
    usedHint = false;
    attempts = 0;
    finishedCard = false;

    deckLabel.textContent = card.deck_name;
    progressText.textContent = `${currentIndex + 1} / ${cards.length}`;
    progressBar.style.width = `${Math.round((currentIndex / cards.length) * 100)}%`;
    wordCategory.textContent = card.category;
    wordText.textContent = card.word;

    feedbackBox.classList.add("d-none");
    hintContainer.classList.toggle("d-none", card.options.length < 4);
    hintBtn.disabled = false;

    optionsGrid.innerHTML = "";
    card.options.forEach((opt, idx) => {
      const col = document.createElement("div");
      col.className = "col-6";

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-outline-primary w-100 option-btn";
      btn.textContent = opt.text;
      btn.dataset.correct = opt.is_correct ? "1" : "0";
      btn.dataset.index = String(idx);

      btn.addEventListener("click", () => handleOptionClick(btn, card));
      col.appendChild(btn);
      optionsGrid.appendChild(col);
    });
  }

  function handleOptionClick(btn, card) {
    if (finishedCard || btn.disabled) return;

    const isCorrect = btn.dataset.correct === "1";
    attempts += 1;

    if (isCorrect) {
      let quality = 5;
      if (usedHint) {
        quality = 3;
      } else if (attempts === 2) {
        quality = 4;
      }
      correctCount += 1;
      finalizeCard(card, quality, true, btn);
    } else {
      btn.classList.remove("btn-outline-primary");
      btn.classList.add("btn-danger");
      btn.disabled = true;

      if (!usedHint && attempts === 1) {
        // Предоставляем вторую попытку
        hintContainer.classList.add("d-none");
        return;
      }

      finalizeCard(card, 1, false, null);
    }
  }

  function finalizeCard(card, quality, isSuccess, clickedBtn) {
    finishedCard = true;
    hintContainer.classList.add("d-none");

    const allBtns = optionsGrid.querySelectorAll("button");
    allBtns.forEach((b) => {
      b.disabled = true;
      if (b.dataset.correct === "1") {
        b.classList.remove("btn-outline-primary");
        b.classList.add("btn-success");
      }
    });

    feedbackStatus.textContent = isSuccess ? "Верно!" : "Неверно";
    feedbackStatus.className = isSuccess ? "fw-semibold mb-1 text-success" : "fw-semibold mb-1 text-danger";
    feedbackTranslation.textContent = card.translation;
    feedbackExample.textContent = card.example ? `Пример: ${card.example}` : "";
    feedbackBox.classList.remove("d-none");

    fetch(answerUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word_id: card.id, quality: quality }),
    }).catch((err) => console.error("Ошибка сохранения ответа:", err));
  }

  hintBtn.addEventListener("click", () => {
    if (finishedCard || usedHint) return;
    usedHint = true;
    hintContainer.classList.add("d-none");

    const wrongBtns = Array.from(optionsGrid.querySelectorAll("button")).filter(
      (b) => b.dataset.correct === "0" && !b.disabled
    );
    // Перемешиваем и скрываем два неверных варианта
    for (let i = wrongBtns.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [wrongBtns[i], wrongBtns[j]] = [wrongBtns[j], wrongBtns[i]];
    }
    wrongBtns.slice(0, 2).forEach((b) => {
      b.disabled = true;
      b.classList.add("hint-hidden");
    });
  });

  nextBtn.addEventListener("click", () => {
    currentIndex += 1;
    renderCard();
  });

  renderCard();
})();
