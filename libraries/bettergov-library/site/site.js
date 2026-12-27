(() => {
  const COPY = Object.assign(
    {
      items: "guides",
      item: "guide",
      latest_label: "Latest guides",
      rail_label: "In this guide",
      source_label: "Source guide",
      source_desc: "What this guide covers and why it matters.",
      part_desc: "Open this part of the guide.",
      path_desc: "A custom lesson sequence built for this guide.",
      filter_aria: "Filter guides by category",
      categories: "categories",
    },
    window.LIBRARY_COPY || {}
  );
  const body = document.body;
  const root = document.querySelector(".doc-body > div");
  if (!root) return;

  const make = (tag, className = "", text = "") => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  const outlineLabel = (heading) => heading.textContent.trim();

  if (body.classList.contains("page-hub")) {
    enhanceHub(root);
  } else {
    enhanceDoc(root);
  }

  function enhanceHub(container) {
    const h1 = container.querySelector(":scope > h1");
    if (!h1) return;
    const intro =
      h1.nextElementSibling && h1.nextElementSibling.tagName === "P"
        ? h1.nextElementSibling
        : null;

    const raw = [];
    let current = null;
    for (const node of [...container.children]) {
      if (node === h1 || node === intro) continue;
      if (node.tagName === "H2") {
        current = { heading: node, nodes: [] };
        raw.push(current);
      } else if (current) {
        current.nodes.push(node);
      }
    }
    if (!raw.length) return;

    const updates = raw.map((entry) => {
      const title = entry.heading.textContent.trim();
      const meta = entry.nodes.find((node) => node.tagName === "P" && node.textContent.includes(" · "));
      const parts = (meta?.textContent || "").split(" · ").map((part) => part.trim());
      const platform = parts[0] || "General";
      const date = parts[1] || "";
      const run = meta?.querySelector("code")?.textContent.trim() || "";
      const source = entry.nodes
        .flatMap((node) => (node.querySelectorAll ? [...node.querySelectorAll("a")] : []))
        .find((link) => /^https?:\/\//i.test(link.getAttribute("href") || ""));
      const products = entry.nodes
        .flatMap((node) =>
          node.tagName === "UL" && node.querySelectorAll ? [...node.querySelectorAll("a")] : []
        )
        .map((link) => {
          const name = link.textContent.trim();
          const lower = name.toLowerCase();
          let desc = COPY.part_desc;
          if (lower.includes("instructional")) {
            desc = COPY.source_desc;
          } else if (lower.includes("learning path")) {
            desc = COPY.path_desc || "A custom lesson sequence built for this guide.";
          } else if (lower.includes("quiz") || lower.includes("knowledge")) {
            desc = "Five questions with explanatory feedback.";
          }
          return { name, href: link.getAttribute("href"), desc };
        });
      return { title, platform, date, run, source, products };
    });

    updates.forEach((update, order) => {
      update._order = order;
    });
    updates.sort((a, b) => {
      const dateA = String(a.date || "");
      const dateB = String(b.date || "");
      if (dateA !== dateB) return dateA < dateB ? 1 : -1;
      return a._order - b._order;
    });

    const platforms = [...new Set(updates.map((item) => item.platform))];

    const hero = make("header", "hub-hero");
    const heroMain = make("div", "hub-hero__main");
    heroMain.append(h1);
    const heroAside = make("div", "hub-hero__aside");
    if (intro) heroAside.append(intro);
    const dateline = make("p", "hub-dateline");
    dateline.append(
      make("span", "", `${updates.length} ${COPY.items}`),
      make("span", "", `${updates.length * 3} learning pages`),
      make("span", "", `${platforms.length} ${COPY.categories}`)
    );
    heroAside.append(dateline);
    hero.append(heroMain, heroAside);

    const bar = make("div", "catalog-bar");
    const barCopy = make("div", "catalog-bar__copy");
    barCopy.append(make("h2", "", COPY.latest_label));
    const count = make("p", "catalog-count", "");
    count.setAttribute("aria-live", "polite");
    barCopy.append(count);

    const filterWrap = make("div", "platform-filter");
    filterWrap.setAttribute("role", "group");
    filterWrap.setAttribute("aria-label", COPY.filter_aria);
    const buttons = [];
    const filterValues = [["all", "All"], ...platforms.map((platform) => [platform, platform])];
    for (const [value, label] of filterValues) {
      const button = make("button", "filter-button", label);
      button.type = "button";
      button.dataset.platform = value;
      button.setAttribute("aria-pressed", value === "all" ? "true" : "false");
      filterWrap.append(button);
      buttons.push(button);
    }
    bar.append(barCopy, filterWrap);

    const PAGE_SIZE = 10;
    let activePlatform = "all";
    let currentPage = 1;

    const grid = make("div", "update-grid");
    const cards = [];
    updates.forEach((update) => {
      const card = make("article", "update-card");
      card.dataset.platform = update.platform;
      if (update.run) card.dataset.run = update.run;

      const cardBody = make("div", "update-card__body");
      const top = make("div", "update-card__top");
      top.append(make("span", "platform-tag", update.platform));
      if (update.date) {
        const time = make("time", "update-card__date", update.date);
        time.dateTime = update.date;
        top.append(time);
      }
      cardBody.append(top, make("h3", "", update.title));

      if (update.source) {
        const sourceRow = make("p", "update-card__source");
        const link = make("a", "", COPY.source_label);
        link.href = update.source.getAttribute("href");
        link.target = "_blank";
        link.rel = "noopener";
        sourceRow.append(link);
        cardBody.append(sourceRow);
      }

      const tracks = make("ol", "product-tracks");
      update.products.forEach((product, productIndex) => {
        const item = make("li");
        const link = make("a", "product-track");
        link.href = product.href;
        link.append(
          make("span", "product-track__num", String(productIndex + 1).padStart(2, "0")),
          make("span", "product-track__name", product.name),
          make("span", "product-track__desc", product.desc)
        );
        item.append(link);
        tracks.append(item);
      });
      card.append(cardBody, tracks);
      grid.append(card);
      cards.push({ update, card });
    });

    const pagination = make("nav", "pagination");
    pagination.setAttribute("aria-label", "Pagination");
    pagination.hidden = true;

    function applyView() {
      const visible = updates.filter(
        (update) => activePlatform === "all" || update.platform === activePlatform
      );
      const pageCount = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
      if (currentPage > pageCount) currentPage = pageCount;
      const start = (currentPage - 1) * PAGE_SIZE;
      const end = Math.min(start + PAGE_SIZE, visible.length);
      const pageItems = new Set(visible.slice(start, end));
      const lead = currentPage === 1 ? visible[start] : null;

      cards.forEach(({ update, card }) => {
        const show = pageItems.has(update);
        card.hidden = !show;
        card.classList.toggle("update-card--lead", show && update === lead);
      });

      if (!visible.length) {
        count.textContent = `No ${COPY.items} found`;
      } else {
        const noun = visible.length === 1 ? COPY.item : COPY.items;
        const suffix = activePlatform === "all" ? "" : ` for ${activePlatform}`;
        count.textContent = `Showing ${start + 1}–${end} of ${visible.length} ${noun}${suffix}`;
      }

      pagination.replaceChildren();
      pagination.hidden = pageCount <= 1;
      if (pageCount <= 1) return;

      const addButton = (label, page, options = {}) => {
        const button = make("button", "page-button", label);
        button.type = "button";
        if (options.ariaLabel) button.setAttribute("aria-label", options.ariaLabel);
        if (options.current) button.setAttribute("aria-current", "page");
        button.disabled = Boolean(options.disabled);
        button.addEventListener("click", () => {
          if (button.disabled || currentPage === page) return;
          currentPage = page;
          applyView();
        });
        pagination.append(button);
      };

      addButton("Previous", currentPage - 1, {
        disabled: currentPage === 1,
        ariaLabel: "Previous page",
      });
      for (let page = 1; page <= pageCount; page += 1) {
        addButton(String(page), page, {
          current: page === currentPage,
          ariaLabel: `Page ${page}`,
        });
      }
      addButton("Next", currentPage + 1, {
        disabled: currentPage === pageCount,
        ariaLabel: "Next page",
      });
    }

    function applyFilter(value) {
      activePlatform = value;
      currentPage = 1;
      buttons.forEach((button) => {
        button.setAttribute("aria-pressed", String(button.dataset.platform === value));
      });
      applyView();
    }

    filterWrap.addEventListener("click", (event) => {
      const button = event.target.closest(".filter-button");
      if (!button) return;
      applyFilter(button.dataset.platform);
    });

    container.replaceChildren(hero, bar, grid, pagination);
    applyView();
  }

  function roleFor(title) {
    const t = title.toLowerCase();
    if (t.startsWith("what you'll be able to do")) return "objectives";
    if (t.startsWith("what changed") || t.startsWith("what this guide covers") || t.startsWith("what this post covers")) return "changed";
    if (t.startsWith("what this means")) return "action";
    if (t === "key concepts" || t === "key services and agencies") return "concepts";
    if (t === "try it") return "practice";
    if (t === "what to do next") return "next";
    if (t === "sources") return "sources";
    if (t === "overview") return "overview";
    if (t === "steps") return "steps";
    if (t === "optional glossary reading sequence") return "sequence";
    if (t === "continue") return "continue";
    if (t === "questions") return "questions";
    if (t === "answers and feedback") return "answers";
    if (t === "alignment") return "alignment";
    return "";
  }

  function quizOptions(list, questionIndex) {
    const items = [...list.querySelectorAll(":scope > li")];
    const lettered =
      items.length > 0 && items.every((item) => /^[a-dA-D]\)\s*/.test(item.textContent.trim()));
    if (!lettered) {
      const ordered = document.createElement("ol");
      ordered.className = "ordering-list";
      items.forEach((item) => ordered.append(make("li", "", item.textContent.trim())));
      return ordered;
    }
    const wrap = make("div", "quiz-options");
    items.forEach((item) => {
      const match = item.textContent.trim().match(/^([a-dA-D])\)\s*(.*)$/s);
      if (!match) return;
      const label = make("label", "quiz-option");
      const input = document.createElement("input");
      input.type = "radio";
      input.name = `quiz-question-${questionIndex}`;
      input.value = match[1].toLowerCase();
      const letter = make("span", "quiz-option__letter", match[1].toLowerCase());
      letter.setAttribute("aria-hidden", "true");
      label.append(input, letter, make("span", "quiz-option__text", match[2]));
      wrap.append(label);
    });
    return wrap;
  }

  function buildMeta(paragraph) {
    const fields = [];
    let current = null;
    for (const node of [...paragraph.childNodes]) {
      const isLabel =
        node.nodeType === Node.ELEMENT_NODE &&
        (node.tagName === "B" || node.tagName === "STRONG") &&
        node.textContent.trim().endsWith(":");
      if (isLabel) {
        current = { label: node.textContent.trim().replace(/:$/, ""), nodes: [] };
        fields.push(current);
      } else if (current) {
        current.nodes.push(node.cloneNode(true));
      }
    }
    if (!fields.length) return null;

    const grid = make("dl", "meta-grid");
    for (const field of fields) {
      const nodes = field.nodes.map((node) => node.cloneNode(true));
      const trim = () => {
        while (nodes.length) {
          const first = nodes[0];
          if (first.nodeType !== Node.TEXT_NODE) break;
          first.textContent = first.textContent.replace(/^\s*(?:·\s*)?/, "");
          if (first.textContent) break;
          nodes.shift();
        }
        while (nodes.length) {
          const last = nodes[nodes.length - 1];
          if (last.nodeType !== Node.TEXT_NODE) break;
          last.textContent = last.textContent.replace(/\s*(?:·\s*)?$/, "");
          if (last.textContent) break;
          nodes.pop();
        }
      };
      trim();
      trim();
      nodes.forEach((node) => {
        if (node.nodeType === Node.TEXT_NODE) {
          node.textContent = node.textContent.replace(/\s+/g, " ");
        }
      });
      const key = field.label
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "");
      const item = make("div", `meta-item meta-item--${key}`);
      item.append(make("dt", "meta-label", field.label));
      const value = make("dd", "meta-value");
      nodes.forEach((node) => value.append(node));
      item.append(value);
      grid.append(item);
    }
    return grid;
  }

  function enhanceDoc(container) {
    const usedIds = new Set();
    const slug = (text) => {
      const base =
        text
          .toLowerCase()
          .replace(/&/g, "and")
          .replace(/[^a-z0-9]+/g, "-")
          .replace(/^-+|-+$/g, "") || "section";
      let id = base;
      let counter = 2;
      while (usedIds.has(id)) {
        id = `${base}-${counter}`;
        counter += 1;
      }
      usedIds.add(id);
      return id;
    };

    const intro = [];
    const raw = [];
    let current = null;
    for (const node of [...container.children]) {
      if (node.tagName === "H2") {
        current = { heading: node, nodes: [] };
        raw.push(current);
      } else if (current) {
        current.nodes.push(node);
      } else {
        intro.push(node);
      }
    }

    const metaIndex = intro.findIndex(
      (node) => node.tagName === "P" && node.querySelector(":scope > b, :scope > strong")
    );
    if (metaIndex >= 0) {
      const metaGrid = buildMeta(intro[metaIndex]);
      if (metaGrid) intro[metaIndex] = metaGrid;
    }

    const sections = raw.map((entry) => {
      const title = outlineLabel(entry.heading);
      const role = roleFor(title);
      const section = make("section", `doc-section${role ? ` doc-section--${role}` : ""}`);
      entry.heading.id = slug(title);
      section.append(entry.heading);

      if (role === "steps") {
        let step = null;
        for (const node of entry.nodes) {
          if (node.tagName === "H3") {
            if (step) section.append(step);
            step = make("div", "path-step");
            node.textContent = node.textContent.replace(/^\d+\.\s*/, "");
            step.append(node);
          } else if (step) {
            step.append(node);
          } else {
            section.append(node);
          }
        }
        if (step) section.append(step);
      } else if (role === "questions") {
        let card = null;
        let questionIndex = 0;
        for (const node of entry.nodes) {
          if (node.tagName === "H3") {
            if (card) section.append(card);
            card = make("div", "quiz-card");
            questionIndex += 1;
            card.append(node);
          } else if (card && node.tagName === "UL") {
            card.append(quizOptions(node, questionIndex));
          } else if (card) {
            card.append(node);
          } else {
            section.append(node);
          }
        }
        if (card) section.append(card);
      } else if (role === "answers") {
        let details = null;
        for (const node of entry.nodes) {
          if (node.tagName === "H3") {
            if (details) section.append(details);
            details = document.createElement("details");
            details.className = "answer-reveal";
            const summary = document.createElement("summary");
            summary.textContent = `${node.textContent.trim()}: show answer and feedback`;
            details.append(summary);
          } else if (details) {
            details.append(node);
          } else {
            section.append(node);
          }
        }
        if (details) section.append(details);
      } else {
        entry.nodes.forEach((node) => section.append(node));
      }
      return { section, heading: entry.heading, label: title };
    });

    container.replaceChildren(...intro, ...sections.map((item) => item.section));

    const shell = document.querySelector(".page-shell");
    const links = [];
    if (shell && sections.length) {
      const rail = make("aside", "doc-rail");
      rail.setAttribute("aria-label", "On this page");
      const label = make(
        "p",
        "rail-label",
        body.classList.contains("page-quiz")
          ? "In this check"
          : body.classList.contains("page-glossary")
            ? "On this page"
            : COPY.rail_label
      );
      const nav = make("nav", "doc-outline");
      nav.setAttribute("aria-label", "Page sections");
      const list = document.createElement("ol");
      sections.forEach((item) => {
        const row = document.createElement("li");
        const link = make("a", "", item.label);
        link.href = `#${item.heading.id}`;
        row.append(link);
        list.append(row);
        links.push(link);
      });
      nav.append(list);
      rail.append(label, nav);
      const sheet = shell.querySelector(".reading-sheet");
      shell.insertBefore(rail, sheet);
      body.classList.add("has-rail");
    }
    setupProgress(links, sections.map((item) => item.heading));
  }

  function setupProgress(links, headings) {
    const bar = document.getElementById("reading-progress-bar");
    let ticking = false;

    const update = () => {
      ticking = false;
      if (bar) {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        const pct = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
        bar.style.transform = `scaleX(${pct})`;
      }
      if (links.length && headings.length) {
        let active = 0;
        headings.forEach((heading, index) => {
          if (heading.getBoundingClientRect().top <= 150) active = index;
        });
        const atBottom =
          window.scrollY > 0 &&
          window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
        if (atBottom) active = headings.length - 1;
        links.forEach((link, index) => {
          const current = index === active;
          link.classList.toggle("is-current", current);
          if (current) link.setAttribute("aria-current", "location");
          else link.removeAttribute("aria-current");
        });
      }
    };

    const schedule = () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    };

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    update();
  }
})();
