const menuButton = document.querySelector("[data-menu-toggle]");
const menu = document.querySelector("[data-menu]");
if (menuButton && menu) {
  menuButton.addEventListener("click", () => menu.classList.toggle("open"));
}

const canvas = document.getElementById("starfield");
if (canvas) {
  const context = canvas.getContext("2d");
  let stars = [];
  const resize = () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    stars = Array.from({ length: 90 }, () => ({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      speed: 0.2 + Math.random() * 0.6,
      size: 1 + Math.random() * 2,
    }));
  };
  const tick = () => {
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = "rgba(0, 212, 255, 0.7)";
    stars.forEach((star) => {
      star.y += star.speed;
      if (star.y > canvas.height) star.y = 0;
      context.beginPath();
      context.arc(star.x, star.y, star.size, 0, Math.PI * 2);
      context.fill();
    });
    requestAnimationFrame(tick);
  };
  window.addEventListener("resize", resize);
  resize();
  tick();
}

document.querySelectorAll("[data-counters]").forEach((section) => {
  const observer = new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) return;
    section.querySelectorAll("[data-count]").forEach((item) => {
      const target = Number(item.dataset.count);
      let value = 0;
      const step = Math.max(1, Math.ceil(target / 50));
      const timer = setInterval(() => {
        value += step;
        item.textContent = value >= target ? target.toLocaleString("vi-VN") : value.toLocaleString("vi-VN");
        if (value >= target) clearInterval(timer);
      }, 25);
    });
    observer.disconnect();
  });
  observer.observe(section);
});

document.querySelectorAll("[data-tabs]").forEach((tabs) => {
  tabs.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      tabs.querySelectorAll("[data-tab]").forEach((item) => item.classList.remove("active"));
      tabs.querySelectorAll(".tab-content").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(button.dataset.tab)?.classList.add("active");
    });
  });
});

const roleSelect = document.querySelector("[data-role-select]");
if (roleSelect) {
  const syncRole = () => {
    document.querySelector("[data-student-fields]").hidden = roleSelect.value !== "student";
    document.querySelector("[data-teacher-fields]").hidden = roleSelect.value !== "teacher";
  };
  roleSelect.addEventListener("change", syncRole);
  syncRole();
}

const password = document.querySelector("[data-password]");
if (password) {
  password.addEventListener("input", () => {
    const strength = document.querySelector("[data-strength]");
    const value = password.value;
    const score = Math.min(100, value.length * 12 + (/[A-Z]/.test(value) ? 15 : 0) + (/\d/.test(value) ? 15 : 0));
    strength.style.width = `${score}%`;
  });
}

document.querySelectorAll("[data-countdown]").forEach((item) => {
  let seconds = Number(item.dataset.countdown);
  setInterval(() => {
    seconds = Math.max(0, seconds - 1);
    item.textContent = `${seconds}s`;
    if (seconds < 15) item.style.color = "#ef4444";
  }, 1000);
});

const runButton = document.querySelector("[data-run-python]");
if (runButton) {
  runButton.addEventListener("click", async () => {
    const code = document.querySelector("[data-python-code]").value;
    const output = document.querySelector("[data-python-output]");
    output.textContent = "Đang chạy...";
    const response = await fetch("/api/run_python", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    const result = await response.json();
    output.textContent = result.error || result.output || "Chương trình không in ra nội dung.";
  });
}

const htmlCode = document.querySelector("[data-html-code]");
const htmlPreview = document.querySelector("[data-html-preview]");
if (htmlCode && htmlPreview) {
  const updatePreview = () => {
    htmlPreview.srcdoc = htmlCode.value;
  };
  htmlCode.addEventListener("input", updatePreview);
  document.querySelectorAll("[data-insert]").forEach((button) => {
    button.addEventListener("click", () => {
      const start = htmlCode.selectionStart;
      const value = button.dataset.insert;
      htmlCode.value = `${htmlCode.value.slice(0, start)}${value}${htmlCode.value.slice(start)}`;
      updatePreview();
    });
  });
  updatePreview();
}

const chartOptions = {
  responsive: true,
  plugins: { legend: { labels: { color: "#e2e8f0" } } },
  scales: {
    y: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.08)" } },
    x: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.08)" } },
  },
};

document.querySelectorAll("[data-bar]").forEach((canvasItem) => {
  const values = canvasItem.dataset.values.split(",").map(Number);
  new Chart(canvasItem, {
    type: "bar",
    data: {
      labels: ["Lớp 6", "Lớp 7", "Lớp 8", "Lớp 9"],
      datasets: [{ label: "% hoàn thành", data: values, backgroundColor: ["#00d4ff", "#10b981", "#f59e0b", "#8b5cf6"] }],
    },
    options: chartOptions,
  });
});

document.querySelectorAll("[data-line]").forEach((canvasItem) => {
  const values = canvasItem.dataset.values.split(",").map(Number);
  new Chart(canvasItem, {
    type: "line",
    data: {
      labels: ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4"],
      datasets: [{ label: "Điểm TB", data: values, borderColor: "#00d4ff", backgroundColor: "rgba(0,212,255,0.15)", tension: 0.35, fill: true }],
    },
    options: chartOptions,
  });
});

document.querySelectorAll("[data-doughnut]").forEach((canvasItem) => {
  const values = canvasItem.dataset.values.split(",").map(Number);
  new Chart(canvasItem, {
    type: "doughnut",
    data: {
      labels: ["Bài học", "Quiz", "Lab"],
      datasets: [{ data: values, backgroundColor: ["#00d4ff", "#8b5cf6", "#10b981"] }],
    },
    options: { responsive: true, plugins: { legend: { labels: { color: "#e2e8f0" } } } },
  });
});

const millionaire = document.querySelector("[data-millionaire]");
if (millionaire) {
  let locked = false;
  let seconds = 30;
  const timerText = document.querySelector("[data-millionaire-timer]");
  const timerBar = document.querySelector("[data-millionaire-timer-bar]");
  const questionText = document.querySelector("[data-question-text]");
  const qNumber = document.querySelector("[data-q-number]");
  const scoreText = document.querySelector("[data-score]");
  const answerGrid = document.querySelector("[data-answer-grid]");
  const modal = document.querySelector("[data-game-modal]");
  const modalContent = document.querySelector("[data-modal-content]");
  const letters = ["A", "B", "C", "D"];

  const resetTimer = () => {
    seconds = 30;
    timerText.textContent = "30s";
    timerBar.style.width = "100%";
  };

  const showModal = (html) => {
    modalContent.innerHTML = html;
    modal.showModal();
  };

  document.querySelector("[data-close-modal]")?.addEventListener("click", () => modal.close());

  const renderQuestion = (question, number, score) => {
    questionText.textContent = question.question;
    qNumber.textContent = number;
    scoreText.textContent = Number(score || 0).toLocaleString("vi-VN");
    answerGrid.innerHTML = "";
    question.options.forEach((option, index) => {
      const button = document.createElement("button");
      button.className = "answer-btn";
      button.dataset.answerIndex = index;
      button.innerHTML = `<strong>${letters[index]}.</strong> <span>${option}</span>`;
      answerGrid.appendChild(button);
    });
    locked = false;
    resetTimer();
  };

  answerGrid.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-answer-index]");
    if (!button || locked) return;
    locked = true;
    button.classList.add("pending");
    const response = await fetch("/games/millionaire/answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answer_index: Number(button.dataset.answerIndex) }),
    });
    const result = await response.json();
    setTimeout(() => {
      answerGrid.querySelectorAll(".answer-btn").forEach((item) => {
        const index = Number(item.dataset.answerIndex);
        item.classList.toggle("correct", index === result.correct_index);
        if (index === Number(button.dataset.answerIndex) && !result.correct) item.classList.add("wrong");
      });
      showModal(`<h2>${result.correct ? "Chính xác!" : "Rất tiếc!"}</h2><p>${result.explanation || ""}</p>`);
      setTimeout(() => {
        if (result.game_over) {
          window.location.href = result.result_url;
        } else {
          renderQuestion(result.next_question, result.q_number, result.score);
        }
      }, 1400);
    }, 700);
  });

  document.querySelectorAll("[data-lifeline]").forEach((button) => {
    button.addEventListener("click", async () => {
      if (button.classList.contains("used")) return;
      const response = await fetch("/games/millionaire/lifeline", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: button.dataset.lifeline }),
      });
      const result = await response.json();
      if (!response.ok) {
        showModal(`<p>${result.error}</p>`);
        return;
      }
      button.classList.add("used");
      if (result.hide_indices) {
        result.hide_indices.forEach((index) => answerGrid.querySelector(`[data-answer-index="${index}"]`)?.classList.add("hidden-choice"));
      }
      if (result.distribution) {
        const bars = result.distribution.map((pct, index) => `<p><span>${letters[index]}</span><b style="width:${pct}%"></b><span>${pct}%</span></p>`).join("");
        showModal(`<h2>🙋 Cả lớp bình chọn</h2><div class="audience-bars">${bars}</div>`);
      }
      if (result.message) showModal(`<h2>📞 Bạn thân nói</h2><p>${result.message}</p>`);
    });
  });

  setInterval(() => {
    if (locked) return;
    seconds = Math.max(0, seconds - 1);
    timerText.textContent = `${seconds}s`;
    timerBar.style.width = `${seconds / 30 * 100}%`;
    if (seconds === 0) {
      const first = answerGrid.querySelector("[data-answer-index]:not(.hidden-choice)");
      first?.click();
    }
  }, 1000);
}

const virusGame = document.querySelector("[data-virus-game]");
if (virusGame) {
  const rows = Number(virusGame.dataset.rows);
  const cols = Number(virusGame.dataset.cols);
  const totalVirus = Number(virusGame.dataset.totalVirus);
  const grid = document.querySelector("[data-virus-grid]");
  const openedCount = document.querySelector("[data-opened-count]");
  const flagCount = document.querySelector("[data-flag-count]");
  const virusLeft = document.querySelector("[data-virus-left]");
  const clock = document.querySelector("[data-virus-clock]");
  const opened = new Set();
  const flagged = new Set();
  const start = Date.now();

  setInterval(() => {
    const elapsed = Math.floor((Date.now() - start) / 1000);
    const minutes = String(Math.floor(elapsed / 60)).padStart(2, "0");
    const seconds = String(elapsed % 60).padStart(2, "0");
    clock.textContent = `${minutes}:${seconds}`;
  }, 1000);

  const renderCell = (index, value, revealVirus = false) => {
    const cell = grid.querySelector(`[data-cell="${index}"]`);
    if (!cell) return;
    cell.classList.remove("covered");
    if (value === -1 || revealVirus) {
      cell.className = "virus-cell virus";
      cell.textContent = "🦠";
      return;
    }
    cell.className = `virus-cell revealed n${Math.min(value, 5)}`;
    cell.textContent = value === 0 ? "" : value;
    opened.add(index);
  };

  const refreshStats = () => {
    openedCount.textContent = opened.size;
    flagCount.textContent = flagged.size;
    virusLeft.textContent = Math.max(0, totalVirus - flagged.size);
  };

  grid.addEventListener("click", async (event) => {
    const cell = event.target.closest("[data-cell]");
    if (!cell) return;
    const index = Number(cell.dataset.cell);
    if (event.shiftKey) {
      const response = await fetch("/games/virus/flag", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ index }),
      });
      const result = await response.json();
      if (!response.ok) return;
      if (result.action === "flagged") {
        flagged.add(index);
        cell.classList.add("flagged");
        cell.textContent = "🚩";
      } else {
        flagged.delete(index);
        cell.classList.remove("flagged");
        cell.textContent = "?";
      }
      refreshStats();
      return;
    }

    const response = await fetch("/games/virus/reveal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ index }),
    });
    const result = await response.json();
    if (!response.ok) return;
    if (result.hit_virus) {
      result.virus_positions.forEach((virusIndex) => renderCell(virusIndex, -1, true));
      setTimeout(() => { window.location.href = result.result_url; }, 1300);
      return;
    }
    result.newly_revealed.forEach((cellIndex) => renderCell(cellIndex, result.hint_grid[cellIndex]));
    refreshStats();
    if (result.game_over) {
      setTimeout(() => { window.location.href = result.result_url; }, 900);
    }
  });
}

document.querySelectorAll("[data-career-open]").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(`[data-career-modal="${button.dataset.careerOpen}"]`)?.showModal();
  });
});

document.querySelectorAll("[data-career-close]").forEach((button) => {
  button.addEventListener("click", () => {
    button.closest("dialog")?.close();
  });
});
