(() => {
  const toggle = document.getElementById("chat-toggle");
  const panel = document.getElementById("chat-panel");
  const close = document.getElementById("chat-close");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const send = document.getElementById("chat-send");
  const messages = document.getElementById("chat-messages");
  const modelSelect = document.getElementById("chat-model");
  const status = document.getElementById("chat-status");
  if (!toggle || !panel || !form || !input || !send || !messages || !modelSelect) return;

  let opened = false;
  let busy = false;
  let config = null;
  let configPromise = null;
  let offlineNoticeShown = false;
  const libraryMatch = window.location.pathname.match(/\/libraries\/([^/]+)\//);
  const API_BASE = window.LIBRARY_API_BASE || (libraryMatch ? `/api/${libraryMatch[1]}` : "/api");

  function setStatus(text) {
    if (status) status.textContent = text;
  }

  function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
  }

  function refreshControls() {
    const ready = Boolean(config && config.available && modelSelect.value);
    input.disabled = busy;
    send.disabled = busy || !ready;
    modelSelect.disabled = busy || !(config && config.available);
  }

  function addMessage(role, text = "") {
    const row = document.createElement("div");
    row.className = `chat-msg chat-msg--${role}`;
    const bubble = document.createElement("div");
    bubble.className = "chat-bubble";
    if (role === "error") bubble.setAttribute("role", "alert");
    const body = document.createElement("p");
    body.className = "chat-text";
    body.textContent = text;
    bubble.appendChild(body);
    row.appendChild(bubble);
    messages.appendChild(row);
    scrollToBottom();
    return { row, bubble, body };
  }

  function addSources(bubble, sources) {
    if (!sources || !sources.length) return;
    const wrap = document.createElement("div");
    wrap.className = "chat-sources";
    const title = document.createElement("p");
    title.className = "chat-sources-title";
    title.textContent = "Sources";
    wrap.appendChild(title);
    const list = document.createElement("ol");
    sources.forEach((source) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.textContent = source.title || source.url || "Source";
      if (source.url) {
        link.href = source.url;
        if (/^https?:\/\//.test(source.url)) {
          link.target = "_blank";
          link.rel = "noopener";
        }
      }
      item.appendChild(link);
      list.appendChild(item);
    });
    wrap.appendChild(list);
    bubble.appendChild(wrap);
    scrollToBottom();
  }

  function setModels(options, disabled) {
    modelSelect.innerHTML = "";
    options.forEach(({ value, label, selected }) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      if (selected) option.selected = true;
      modelSelect.appendChild(option);
    });
    modelSelect.disabled = disabled;
  }

  async function loadConfig() {
    if (configPromise) return configPromise;
    configPromise = (async () => {
      try {
        const response = await fetch(`${API_BASE}/config`, { cache: "no-store" });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        config = await response.json();
        const models = config.models || [];
        const options = (config.model_options && config.model_options.length)
          ? config.model_options
          : models.map((name) => ({ value: name, label: name }));
        if (options.length && config.available !== false) {
          setModels(
            options.map((option) => ({
              value: option.value,
              label: option.label || option.value,
              selected: option.value === config.default_model,
            })),
            false
          );
          const count = Number(config.documents || 0).toLocaleString();
          setStatus(`${config.provider_label || config.provider || "Chat"} · ${count} documents`);
        } else {
          setModels([{ value: "", label: "no provider", selected: true }], true);
          setStatus(config.error || "No chat provider is ready");
        }
      } catch (error) {
        config = {
          available: false,
          models: [],
          error: "Backend offline — run uv run python bot/web.py",
        };
        setModels([{ value: "", label: "backend offline", selected: true }], true);
        setStatus(config.error);
      }
      refreshControls();
      return config;
    })();
    return configPromise;
  }

  function setBusy(value) {
    busy = value;
    send.textContent = value ? "Sending…" : "Send";
    refreshControls();
  }

  function openPanel() {
    panel.hidden = false;
    toggle.setAttribute("aria-expanded", "true");
    toggle.hidden = true;
    if (!opened) {
      opened = true;
      addMessage(
        "assistant",
        "Ask about the knowledge vault. Answers use retrieved passages and cite their sources."
      );
    }
    loadConfig().then(() => {
      refreshControls();
      if (!config.available && !offlineNoticeShown) {
        offlineNoticeShown = true;
        addMessage(
          "error",
          config.error || "No chat provider is ready. Add OPENROUTER_API_KEY to .env or start Ollama with a local model."
        );
      }
      if (!busy) input.focus();
    });
  }

  function closePanel() {
    panel.hidden = true;
    toggle.setAttribute("aria-expanded", "false");
    toggle.hidden = false;
    toggle.focus();
  }

  toggle.addEventListener("click", openPanel);
  if (close) close.addEventListener("click", closePanel);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) closePanel();
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question || busy) return;
    if (!config || !config.available) {
      addMessage("error", config?.error || "No chat provider is ready. Add OPENROUTER_API_KEY to .env or start Ollama.");
      return;
    }
    input.value = "";
    addMessage("user", question);
    const assistantMessage = addMessage("assistant", "Thinking…");
    let answer = "";
    let sources = [];
    let gotError = null;
    setBusy(true);
    try {
      const response = await fetch(`${API_BASE}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          model: modelSelect.value || undefined,
          k: 6,
        }),
      });
      if (!response.ok || !response.body) throw new Error(`HTTP ${response.status}`);
      assistantMessage.body.textContent = "";
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      const handleEvent = (payload) => {
        if (payload.sources) sources = payload.sources;
        if (typeof payload.token === "string") {
          answer += payload.token;
          assistantMessage.body.textContent = answer;
          scrollToBottom();
        }
        if (payload.error) gotError = payload.error;
      };
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        let newline;
        while ((newline = buffer.indexOf("\n")) >= 0) {
          const line = buffer.slice(0, newline).trim();
          buffer = buffer.slice(newline + 1);
          if (line) handleEvent(JSON.parse(line));
        }
      }
      if (buffer.trim()) handleEvent(JSON.parse(buffer.trim()));
      if (gotError) {
        assistantMessage.row.className = "chat-msg chat-msg--error";
        assistantMessage.bubble.setAttribute("role", "alert");
        assistantMessage.body.textContent = answer ? `${answer}\n\nError: ${gotError}` : gotError;
      } else if (!answer.trim()) {
        assistantMessage.body.textContent = "No answer returned.";
      } else {
        addSources(assistantMessage.bubble, sources);
      }
    } catch (error) {
      assistantMessage.row.className = "chat-msg chat-msg--error";
      assistantMessage.bubble.setAttribute("role", "alert");
      assistantMessage.body.textContent =
        "Chat request failed. Make sure the site is served by `uv run python bot/web.py` and Ollama is running.";
    } finally {
      setBusy(false);
    }
  });

  loadConfig();
})();
