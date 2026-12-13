/* CESEC Estudos — interações */
(function () {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  /* ------------------------------ Toast ---------------------------------- */
  function toast(message, type = "info") {
    let stack = $(".toast-stack");
    if (!stack) {
      stack = document.createElement("div");
      stack.className = "toast-stack";
      document.body.appendChild(stack);
    }
    const el = document.createElement("div");
    el.className = `toast toast-${type}`;
    el.innerHTML = `<span>${type === "success" ? "✓" : type === "error" ? "!" : "i"}</span><p>${escapeHtml(message)}</p>`;
    stack.appendChild(el);
    requestAnimationFrame(() => el.classList.add("is-visible"));
    setTimeout(() => {
      el.classList.remove("is-visible");
      setTimeout(() => el.remove(), 250);
    }, 3400);
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = String(text);
    return div.innerHTML;
  }

  function updateReviewButtons(questionId, marked) {
    $$(`[data-review-toggle][data-question-id="${questionId}"]`).forEach((btn) => {
      btn.dataset.marked = String(marked);
      btn.classList.toggle("is-marked", marked);
      const label = $("[data-review-label]", btn);
      if (label) label.textContent = marked ? "★ Na revisão" : "☆ Revisar depois";
    });
  }

  $$("[data-review-toggle]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const questionId = Number(btn.dataset.questionId);
      if (!questionId) return;
      const next = btn.dataset.marked !== "true";
      btn.disabled = true;
      try {
        await postJSON("/api/review", { question_id: questionId, marked: next });
        updateReviewButtons(questionId, next);
        toast(next ? "Questão adicionada à revisão." : "Questão removida da revisão.", next ? "success" : "info");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        btn.disabled = false;
      }
    });
  });

  async function postJSON(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      credentials: "same-origin",
    });
    let data = null;
    try { data = await res.json(); } catch (_) {}
    if (!res.ok) {
      const message = (data && (data.detail || data.message)) || "Não foi possível salvar. Tente novamente.";
      throw new Error(message);
    }
    return data;
  }

  /* --------------------------- Alertas / login ---------------------------- */
  $$("[data-dismiss]").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest(".alert")?.remove());
  });

  const demoBtn = $("[data-fill-demo]");
  if (demoBtn) {
    demoBtn.addEventListener("click", () => {
      const form = $(".stack-form");
      if (!form) return;
      form.querySelector('input[name="email"]').value = demoBtn.dataset.email;
      form.querySelector('input[name="password"]').value = demoBtn.dataset.password;
      form.querySelector('input[name="email"]').focus();
    });
  }

  /* ---------------------------- Filtros de tópicos ------------------------ */
  function initTopicFilters() {
    $$("[data-topic-list]").forEach((list) => {
      const scope = list.closest(".section-block") || list.closest("section") || document;
      const search = $("[data-topic-search]", scope);
      const subjectFilter = $("[data-subject-filter]", scope);
      const chips = $$("[data-status-filter]", scope);
      const empty = $("[data-empty-state]", scope);
      const loadBtn = $("[data-load-more]", scope);
      const countEl = $("[data-visible-count]", scope);
      const rows = $$(".topic-row", list);

      let status = "todos";
      let limit = Number(list.dataset.limit || 18) || 18;
      let visible = 0;

      function apply(resetLimit = false) {
        if (resetLimit) limit = Number(list.dataset.limit || 18) || 18;
        const query = (search?.value || "").trim().toLowerCase();
        const subject = subjectFilter?.value || "";
        const matched = [];
        rows.forEach((row) => {
          const okSubject = !subject || row.dataset.subject === subject;
          const okStatus = status === "todos" || row.dataset.status === status;
          const okQuery = !query || (row.dataset.search || "").includes(query);
          if (okSubject && okStatus && okQuery) matched.push(row);
        });
        rows.forEach((row) => row.classList.add("is-hidden"));
        matched.slice(0, limit).forEach((row) => row.classList.remove("is-hidden"));
        visible = Math.min(limit, matched.length);
        if (empty) empty.hidden = matched.length !== 0;
        if (loadBtn) {
          const wrap = loadBtn.closest(".load-more-wrap");
          const hasMore = matched.length > limit;
          if (wrap) wrap.classList.toggle("is-hidden", !hasMore);
          else loadBtn.classList.toggle("is-hidden", !hasMore);
        }
        if (countEl) {
          countEl.textContent = matched.length
            ? `${visible} de ${matched.length} tópicos`
            : "Nenhum tópico encontrado";
        }
      }

      search?.addEventListener("input", () => apply(true));
      subjectFilter?.addEventListener("change", () => apply(true));
      chips.forEach((chip) => {
        chip.addEventListener("click", () => {
          chips.forEach((c) => c.classList.remove("is-active"));
          chip.classList.add("is-active");
          status = chip.dataset.statusFilter;
          apply(true);
        });
      });
      loadBtn?.addEventListener("click", () => {
        limit += Number(list.dataset.limit || 18) || 18;
        apply();
      });
      apply();
    });
  }
  initTopicFilters();

  /* ------------------------------- Player -------------------------------- */
  $$(".video-facade").forEach((facade) => {
    facade.addEventListener("click", () => {
      const frame = facade.closest(".video-frame");
      const id = frame?.dataset.videoId;
      if (!id) return;
      const iframe = document.createElement("iframe");
      iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?autoplay=1&rel=0&modestbranding=1`;
      iframe.title = frame.dataset.videoTitle || "Vídeo-aula";
      iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      iframe.allowFullscreen = true;
      frame.innerHTML = "";
      frame.appendChild(iframe);
    });
  });

  /* ---------------------------- Progresso do tópico ----------------------- */
  const videoBtn = $("#videoDoneBtn");
  const completeBtn = $("#topicCompleteBtn");
  const topicSlug = videoBtn?.dataset.topic || completeBtn?.dataset.topic;

  function setVideoUI(done) {
    if (!videoBtn) return;
    videoBtn.dataset.done = String(done);
    videoBtn.classList.toggle("is-done", done);
    const label = $("[data-video-btn-label]", videoBtn);
    if (label) label.textContent = done ? "Vídeo concluído ✓" : "Marcar vídeo como concluído";
    const hint = $("[data-video-hint]");
    if (hint) hint.textContent = done
      ? "Clique novamente se quiser desmarcar."
      : "Você pode pular o vídeo, mas ele ajuda a fixar o conteúdo.";
    const check = $("[data-check-video]");
    if (check) {
      check.classList.toggle("is-done", done);
      const small = check.querySelector("small");
      if (small) small.textContent = done ? "Concluído" : "Assistir e marcar";
    }
    if (completeBtn) completeBtn.dataset.videoDone = String(done);
    refreshCompleteButton();
  }

  function setCompleteUI(done) {
    if (!completeBtn) return;
    completeBtn.dataset.done = String(done);
    completeBtn.textContent = done ? "Tópico concluído ✓" : "Concluir tópico";
    const check = $("[data-check-topic]");
    if (check) {
      check.classList.toggle("is-done", done);
      const small = check.querySelector("small");
      if (small) small.textContent = done ? "Finalizado" : "Falta concluir";
    }
    const pill = $("[data-topic-status]");
    if (pill) {
      if (done) {
        pill.className = "status-pill status-concluido";
        pill.textContent = "Concluído";
      } else {
        const videoDone = videoBtn?.dataset.done === "true";
        pill.className = `status-pill status-${videoDone ? "andamento" : "pendente"}`;
        pill.textContent = videoDone ? "Em andamento" : "Pendente";
      }
    }
    refreshCompleteButton();
  }

  function refreshCompleteButton() {
    if (!completeBtn) return;
    const done = completeBtn.dataset.done === "true";
    const videoDone = completeBtn.dataset.videoDone === "true";
    const hasAnswers = completeBtn.dataset.hasAnswers === "true";
    // Se não há questões no tópico, o botão pode ser liberado só com o vídeo.
    const hasQuestions = $$(".quiz-card[data-question]").length > 0;
    completeBtn.disabled = !done && (!videoDone || (hasQuestions && !hasAnswers));
  }

  videoBtn?.addEventListener("click", async () => {
    const next = videoBtn.dataset.done !== "true";
    videoBtn.disabled = true;
    try {
      const data = await postJSON("/api/progress/video", { topic_slug: topicSlug, done: next });
      setVideoUI(next);
      setCompleteUI(Boolean(data.completed));
      toast(next ? "Vídeo concluído! Agora pratique com as questões." : "Vídeo desmarcado.", next ? "success" : "info");
      if (next) {
        setTimeout(() => {
          $("#passo-questoes")?.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 500);
      }
    } catch (err) {
      toast(err.message, "error");
    } finally {
      videoBtn.disabled = false;
    }
  });

  completeBtn?.addEventListener("click", async () => {
    const isDone = completeBtn.dataset.done === "true";
    if (isDone) {
      if (!confirm("Quer desmarcar este tópico como concluído?")) return;
    }
    const videoDone = completeBtn.dataset.videoDone === "true";
    const hasAnswers = completeBtn.dataset.hasAnswers === "true";
    const hasQuestions = $$(".quiz-card[data-question]").length > 0;
    if (!isDone && !videoDone) {
      toast("Marque o vídeo como concluído primeiro.", "error");
      return;
    }
    if (!isDone && hasQuestions && !hasAnswers) {
      toast("Responda pelo menos uma questão para concluir o tópico.", "error");
      $("#passo-questoes")?.scrollIntoView({ behavior: "smooth" });
      return;
    }
    completeBtn.disabled = true;
    try {
      const data = await postJSON("/api/progress/topic", { topic_slug: topicSlug, done: !isDone });
      setCompleteUI(!isDone);
      toast(!isDone ? "Tópico concluído! Progresso atualizado. 🎉" : "Tópico reaberto.", "success");
      if (!isDone) {
        const next = $(".lesson-sidebar .btn-primary");
        if (next) next.classList.add("pulse-once");
      }
    } catch (err) {
      toast(err.message, "error");
    } finally {
      refreshCompleteButton();
    }
  });

  if (completeBtn) refreshCompleteButton();

  /* --------------------------------- Quiz -------------------------------- */
  function answerCard(card, chosen) {
    const qid = card.dataset.questionId;
    const options = $$(".quiz-option", card);
    options.forEach((opt) => {
      opt.disabled = true;
      opt.classList.remove("is-selected");
    });
    options[chosen]?.classList.add("is-selected");

    postJSON("/api/answer", { question_id: Number(qid), chosen, context: "topico" })
      .then((data) => {
        card.dataset.answered = "true";
        card.dataset.correct = String(data.correct);
        card.dataset.chosen = String(chosen);
        card.dataset.correctIndex = String(data.correct_index);
        options.forEach((opt, index) => {
          if (index === data.correct_index) opt.classList.add("is-correct");
          else if (index === chosen && !data.correct) opt.classList.add("is-wrong");
          else opt.classList.add("is-muted");
        });
        const feedback = $("[data-feedback]", card);
        if (feedback) {
          feedback.hidden = false;
          feedback.classList.toggle("is-correct", data.correct);
          feedback.classList.toggle("is-wrong", !data.correct);
          const head = $("[data-feedback-head]", feedback);
          if (head) {
            head.textContent = data.correct
              ? "✓ Você acertou!"
              : `✕ Quase! A correta é a alternativa ${"ABCDE"[data.correct_index]}.`;
          }
          const exp = $("[data-explanation]", feedback);
          if (exp) exp.textContent = data.explanation;
        }
        if (data.reviewed) updateReviewButtons(qid, true);
        markQuestionsAnswered();
        if (data.correct) toast("Acertou! Explicação liberada.", "success");
      })
      .catch((err) => {
        options.forEach((opt) => (opt.disabled = false));
        toast(err.message, "error");
      });
  }

  $$(".quiz-card[data-question]").forEach((card) => {
    $$(".quiz-option", card).forEach((opt) => {
      opt.addEventListener("click", () => {
        if (card.dataset.answered === "true") return;
        answerCard(card, Number(opt.dataset.index));
      });
    });
  });

  function markQuestionsAnswered() {
    const answered = $$(".quiz-card[data-question][data-answered='true']").length;
    const total = $$(".quiz-card[data-question]").length;
    const check = $("[data-check-questions]");
    if (check && answered > 0) {
      check.classList.add("is-done");
      const small = check.querySelector("small");
      if (small) small.textContent = `${answered} de ${total} respondida${answered !== 1 ? "s" : ""}`;
    }
    if (completeBtn && answered > 0) {
      completeBtn.dataset.hasAnswers = "true";
      refreshCompleteButton();
    }
    if (total && answered === total) {
      toast("Bateria concluída! Você pode concluir o tópico.", "success");
      refreshCompleteButton();
    }
  }

  $("[data-retry-wrong]")?.addEventListener("click", () => {
    let count = 0;
    $$(".quiz-card[data-question]").forEach((card) => {
      if (card.dataset.answered === "true" && card.dataset.correct === "false") {
        count += 1;
        delete card.dataset.answered;
        delete card.dataset.correct;
        delete card.dataset.chosen;
        delete card.dataset.correctIndex;
        $$(".quiz-option", card).forEach((opt) => {
          opt.disabled = false;
          opt.classList.remove("is-correct", "is-wrong", "is-muted", "is-selected");
        });
        const feedback = $("[data-feedback]", card);
        if (feedback) {
          feedback.hidden = true;
          feedback.classList.remove("is-correct", "is-wrong");
        }
      }
    });
    if (count) {
      toast(`${count} questão${count !== 1 ? "s" : ""} liberada${count !== 1 ? "s" : ""} para refazer.`, "info");
      $(".quiz-card[data-question]")?.scrollIntoView({ behavior: "smooth", block: "center" });
    } else {
      toast("Você não tem questões erradas para refazer.", "info");
    }
  });

  /* ------------------------------- Simulado ------------------------------- */
  const simForm = $("[data-simulado-form]");
  if (simForm) {
    const cards = $$(".sim-question", simForm);
    const answeredEl = $("[data-sim-answered]");
    const submitBtn = $("[data-sim-submit]");

    function updateAnswered() {
      const answered = cards.filter((card) => $("input:checked", card)).length;
      if (answeredEl) answeredEl.textContent = String(answered);
      return answered;
    }
    simForm.addEventListener("change", updateAnswered);
    updateAnswered();

    simForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const answered = updateAnswered();
      const unanswered = cards.length - answered;
      if (answered === 0) {
        toast("Responda pelo menos uma questão antes de corrigir.", "error");
        return;
      }
      if (unanswered > 0 && !confirm(`Você deixou ${unanswered} questão(ões) em branco. Corrigir mesmo assim?`)) {
        return;
      }
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Corrigindo...";
      }
      const answers = {};
      const ids = [];
      cards.forEach((card) => {
        const id = card.dataset.questionId;
        ids.push(Number(id));
        const checked = $("input:checked", card);
        if (checked) answers[id] = Number(checked.value);
      });
      try {
        const data = await postJSON("/api/simulado", { question_ids: ids, answers });
        data.results.forEach((result) => {
          const card = simForm.querySelector(`.sim-question[data-question-id="${result.id}"]`);
          if (!card) return;
          $$(".sim-option", card).forEach((label, index) => {
            const input = $("input", label);
            if (input) input.disabled = true;
            if (index === result.correct_index) label.classList.add("is-correct-answer");
            if (result.chosen === index && !result.is_correct) label.classList.add("is-wrong");
            if (result.chosen === index) label.classList.add("is-selected");
          });
          const feedback = $("[data-feedback]", card);
          if (feedback) {
            feedback.hidden = false;
            feedback.classList.toggle("is-correct", result.is_correct);
            feedback.classList.toggle("is-wrong", !result.is_correct);
            const head = $("[data-feedback-head]", feedback);
            if (head) {
              head.textContent = result.chosen === null
                ? `Em branco · A correta é ${"ABCDE"[result.correct_index]}.`
                : result.is_correct
                  ? "✓ Você acertou!"
                  : `✕ Resposta incorreta · A correta é ${"ABCDE"[result.correct_index]}.`;
            }
            const exp = $("[data-explanation]", feedback);
            if (exp) exp.textContent = result.explanation;
          }
          if (result.chosen !== null && !result.is_correct) {
            updateReviewButtons(result.id, true);
          }
        });
        showSimResult(data);
        toast(`Simulado corrigido: ${data.correct} de ${data.total} acertos.`, data.score >= 60 ? "success" : "info");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = "Corrigir novamente";
        }
      }
    });
  }

  function showSimResult(data) {
    const panel = $("[data-sim-result]");
    if (!panel) return;
    panel.hidden = false;
    const ring = $("[data-result-ring]", panel);
    if (ring) ring.style.setProperty("--pct", data.score);
    const score = $("[data-result-score]", panel);
    if (score) score.textContent = `${data.score}%`;
    const title = $("[data-result-title]", panel);
    if (title) {
      title.textContent = data.score >= 80 ? "Excelente resultado! 🏆"
        : data.score >= 60 ? "Você está no caminho certo! 💪"
        : "Bora revisar e tentar de novo! 🌱";
    }
    const text = $("[data-result-text]", panel);
    if (text) {
      text.textContent = `Você acertou ${data.correct} de ${data.total} questões (${data.answered} respondidas). Confira abaixo o comentário de cada uma.`;
    }
    panel.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  /* -------------------------- Atalhos de teclado -------------------------- */
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      const alert = $(".alert-dismissible");
      if (alert) alert.remove();
    }
  });
})();
