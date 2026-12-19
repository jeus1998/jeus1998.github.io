// Use UTC arithmetic on KST calendar dates, independent of the visitor's time zone.
window.createPostCalendar = (rows, onChange) => {
  const panel = document.getElementById("records");
  if (!panel) return;
  const find = (selector) => panel.querySelector(selector);
  const grid = find(".calendar-grid");
  const scroll = find(".calendar-scroll");
  const month = find(".calendar-month");
  const year = find("select");
  const hint = find("[data-hint]");
  const clear = document.querySelector(".clear-day");
  const search = document.querySelector("[data-post-search] input");
  const iso = (date) => date.toISOString().slice(0, 10);
  const koreaDay = (stamp) => iso(new Date(Date.parse(stamp) + 9 * 3600000));
  const toDate = (day) => new Date(day + "T00:00:00Z");
  const today = koreaDay(new Date().toISOString());
  const days = new Map();
  const weekdays = "일월화수목금토";
  let earliest = today;

  function add(key, row, label) {
    if (!key || key > today) return;
    if (key < earliest) earliest = key;
    if (!days.has(key)) days.set(key, new Map());
    const posts = days.get(key);
    if (!posts.has(row)) posts.set(row, label);
    else if (posts.get(row) !== label) posts.set(row, "작성·수정");
  }

  for (const row of rows) {
    const [created, edited] = row.querySelectorAll(".post-stamp time");
    if (created) add(koreaDay(created.dateTime), row, "작성");
    if (edited) add(koreaDay(edited.dateTime), row, "수정");
    for (const day of (row.dataset.editDays || "").split(",")) add(day, row, "수정");
  }

  function readDay() {
    const day = new URL(location.href).searchParams.get("date");
    return day && /^\d{4}-\d{2}-\d{2}$/.test(day) && day <= today &&
      day.slice(0, 4) >= earliest.slice(0, 4) && Number.isFinite(+toDate(day)) &&
      iso(toDate(day)) === day ? day : "";
  }

  let selected = readDay();
  let mode = "year";
  let monthKey = (selected || today).slice(0, 7);
  const start = new Date(+toDate(today) - 364 * 86400000);
  year.add(new Option("최근 1년", "recent"));
  for (let y = Number(today.slice(0, 4)); y >= Number(earliest.slice(0, 4)); y--) {
    year.add(new Option(y + "년", String(y)));
  }

  function label(day) {
    const date = toDate(day);
    return date.getUTCFullYear() + "년 " + (date.getUTCMonth() + 1) + "월 " +
      date.getUTCDate() + "일 (" + weekdays[date.getUTCDay()] + ")";
  }

  function describe(day) {
    const posts = days.get(day);
    if (!posts) return label(day) + " · 기록 없음";
    const edits = Array.from(posts.values()).filter(value => value === "수정").length;
    return label(day) + " · 작성 " + (posts.size - edits) + "개 · 수정 " + edits + "개";
  }

  function resetHint() {
    hint.textContent = selected ? describe(selected) : "날짜를 선택하면 그날 작성하거나 수정한 글을 볼 수 있어요.";
  }

  function draw() {
    const annual = mode === "year";
    const recent = annual && year.value === "recent";
    const first = annual ? (recent ? start : toDate(year.value + "-01-01")) : toDate(monthKey + "-01");
    const last = new Date(first);
    if (recent) last.setUTCDate(last.getUTCDate() + 364);
    else last.setUTCMonth(last.getUTCMonth() + (annual ? 12 : 1), 0);

    year.hidden = !annual;
    month.hidden = annual;
    month.querySelector("strong").textContent = monthKey.slice(0, 4) + "년 " + Number(monthKey.slice(5)) + "월";
    find("[data-prev]").disabled = monthKey <= earliest.slice(0, 4) + "-01";
    find("[data-next]").disabled = monthKey >= today.slice(0, 7);
    panel.querySelectorAll("[data-mode]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.mode === mode));
    });
    grid.replaceChildren();
    grid.classList.toggle("is-month", !annual);
    const offset = first.getUTCDay();
    const columns = Math.ceil((offset + 1 + (last - first) / 86400000) / 7);
    grid.style.setProperty("--weeks", columns);
    function place(node, column, line) {
      node.style.gridColumn = column;
      node.style.gridRow = line;
      grid.append(node);
    }
    function caption(text, column, line) {
      const span = document.createElement("span");
      span.textContent = text;
      if (annual && column === 1) span.className = "calendar-weekday";
      span.setAttribute("aria-hidden", "true");
      place(span, column, line);
    }
    Array.from(weekdays).forEach((day, i) => {
      if (!annual || i % 2) caption(day, annual ? 1 : i + 1, annual ? i + 2 : 1);
    });

    let active = 0, total = 0;
    let lastMonthColumn = -4;
    let index = offset;
    for (const date = new Date(first); date <= last; date.setUTCDate(date.getUTCDate() + 1), index++) {
      const key = iso(date);
      const count = days.get(key)?.size || 0;
      const col = Math.floor(index / 7) + 2;
      if (annual && (date.getUTCDate() === 1 || (index === offset && date.getUTCDate() <= 20)) &&
          col - lastMonthColumn >= 2 && col <= columns) {
        caption(date.getUTCMonth() + 1 + "월", col, 1);
        lastMonthColumn = col;
      }
      const cell = document.createElement("button");
      cell.type = "button";
      cell.dataset.day = key;
      cell.tabIndex = -1;
      cell.disabled = key > today;
      cell.className = count ? "has-posts" : "";
      if (key === today) cell.setAttribute("aria-current", "date");
      cell.setAttribute("aria-pressed", String(key === selected));
      cell.title = cell.disabled ? label(key) : describe(key);
      cell.setAttribute("aria-label", cell.title);
      if (!annual) cell.append(String(date.getUTCDate()));
      if (count) {
        total += count;
        active++;
        const number = document.createElement("b");
        number.textContent = count + (annual ? "" : "개");
        if (annual && count >= 100) cell.classList.add("wide");
        cell.append(number);
      }
      place(cell, annual ? col : date.getUTCDay() + 1, annual ? date.getUTCDay() + 2 : col);
    }
    find(".calendar-total").textContent = active + "일 기록 · 총 " + total.toLocaleString("ko-KR") + "건";
    resetHint();
    const target = grid.querySelector('[aria-pressed="true"]') || Array.from(grid.querySelectorAll("button:enabled")).pop();
    if (target) {
      target.tabIndex = 0;
      scroll.scrollLeft = annual ? target.offsetLeft - scroll.clientWidth / 2 : 0;
    }
  }

  function filter() {
    clear.hidden = !selected;
    document.querySelector(".category-directory-link").hidden = !!selected;
    document.getElementById("posts-heading").textContent = selected ? label(selected) : "최근 기록";
    document.querySelector("[data-results-heading]").textContent = selected ? "이날의 글" : "모든 글";
    search.placeholder = selected ? "이날의 글에서 검색" : "제목, 내용, 카테고리로 검색";
    for (const row of rows) {
      const action = days.get(selected)?.get(row);
      const dates = row.querySelector(".post-dates");
      if (action) dates.dataset.activityLabel = action;
      else delete dates.dataset.activityLabel;
    }
    resetHint();
  }

  function select(day) {
    const url = new URL(location.href);
    if (day) url.searchParams.set("date", day);
    else url.searchParams.delete("date");
    url.hash = "records";
    if (url.href !== location.href) history.pushState(null, "", url);
    selected = day;
    if (day) monthKey = day.slice(0, 7);
    search.value = "";
    filter();
    onChange();
    for (const cell of grid.querySelectorAll("button")) {
      cell.setAttribute("aria-pressed", String(cell.dataset.day === day));
    }
    if (day) panel.scrollIntoView({block: "start"});
  }

  function showSelectedPeriod() {
    monthKey = (selected || today).slice(0, 7);
    year.value = selected && selected < iso(start) ? selected.slice(0, 4) : "recent";
    draw();
  }

  grid.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (button) select(button.dataset.day);
  });
  for (const type of ["mouseover", "focusin"]) {
    grid.addEventListener(type, event => {
      const button = event.target.closest("button");
      if (button) hint.textContent = button.title;
      if (type === "focusin" && button) {
        grid.querySelector('[tabindex="0"]')?.setAttribute("tabindex", "-1");
        button.tabIndex = 0;
      }
    });
  }
  grid.addEventListener("mouseleave", resetHint);
  grid.addEventListener("focusout", resetHint);
  grid.addEventListener("keydown", event => {
    const horizontal = mode === "year" ? 7 : 1;
    const vertical = mode === "year" ? 1 : 7;
    const step = {ArrowLeft: -horizontal, ArrowRight: horizontal, ArrowUp: -vertical, ArrowDown: vertical}[event.key];
    if (!step) return;
    event.preventDefault();
    const date = toDate(event.target.dataset.day);
    date.setUTCDate(date.getUTCDate() + step);
    grid.querySelector('[data-day="' + iso(date) + '"]')?.focus();
  });
  year.addEventListener("change", draw);
  for (const button of panel.querySelectorAll("[data-mode]")) {
    button.addEventListener("click", () => {
      if (mode === button.dataset.mode) return;
      mode = button.dataset.mode;
      if (mode === "month" && year.value !== "recent" && !monthKey.startsWith(year.value)) {
        monthKey = year.value === today.slice(0, 4) ? today.slice(0, 7) : year.value + "-01";
      }
      if (mode === "year" && (year.value !== "recent" || monthKey < iso(start).slice(0, 7))) {
        year.value = monthKey.slice(0, 4);
      }
      draw();
    });
  }
  for (const [selector, step] of [["[data-prev]", -1], ["[data-next]", 1]]) {
    find(selector).addEventListener("click", () => {
      const date = toDate(monthKey + "-01");
      date.setUTCMonth(date.getUTCMonth() + step);
      monthKey = iso(date).slice(0, 7);
      draw();
    });
  }
  find("[data-today]").addEventListener("click", () => {
    select(today);
    showSelectedPeriod();
  });
  clear.addEventListener("click", () => select(""));
  window.addEventListener("popstate", () => {
    selected = readDay();
    showSelectedPeriod();
    filter();
    onChange();
  });
  panel.hidden = false;
  showSelectedPeriod();
  filter();
  return {matches: row => !selected || days.get(selected)?.has(row)};
};
