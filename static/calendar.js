const calendarDialog = document.getElementById("reading-calendar");
const calendarMonthFormat = new Intl.DateTimeFormat(undefined, { month: "long", year: "numeric" });
const calendarDateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "full" });
let calendarMonth;
let calendarSelection;

function calendarDate(year, month, day = 1) {
  const date = new Date();
  date.setHours(12, 0, 0, 0);
  date.setFullYear(year, month, day);
  return date;
}

function calendarDayKey(date) {
  return [String(date.getFullYear()).padStart(4, "0"), date.getMonth() + 1, date.getDate()]
    .map(part => String(part).padStart(2, "0")).join("-");
}

function calendarDayActivity(date) {
  const day = calendarDayKey(date);
  return {
    chapters: readingProfile.days[day] || [],
    time: sumSamples(readingProfile.dailyTime?.[day]),
    streak: readingProfile.streakDays.includes(day),
    versionTime: readingProfile.versionTime?.[day] || {},
  };
}

function renderCalendarDay() {
  const { chapters, time, streak, versionTime } = calendarDayActivity(calendarSelection);
  $("calendar-day-title").textContent = calendarDateFormat.format(calendarSelection);
  $("calendar-day-time").textContent = durationLabel(time);
  $("calendar-day-chapters").textContent = chapters.length;
  $("calendar-day-credit").textContent = streak ? "Yes" : "No";

  const byVersion = new Map(Object.keys(versionTime).map(id => [id, 0]));
  for (const chapter of chapters) {
    const id = chapter.split("/")[1];
    byVersion.set(id, (byVersion.get(id) || 0) + 1);
  }
  const items = [...byVersion].map(([id, count]) => {
    const item = document.createElement("li");
    const name = editions.get(id)?.name || id;
    const duration = versionTime[id] ? ` · ${durationLabel(sumSamples(versionTime[id]))}` : "";
    item.textContent = `${name} · ${count} ${count === 1 ? "chapter" : "chapters"} read${duration}`;
    return item;
  });
  $("calendar-day-versions").replaceChildren(...items);
}

function renderCalendarMonth(focusDay = false) {
  const year = calendarMonth.getFullYear();
  const month = calendarMonth.getMonth();
  const today = localDate();
  $("calendar-month-title").textContent = calendarMonthFormat.format(calendarMonth);
  $("calendar-month").value = month;
  $("calendar-year").value = year;
  $("calendar-previous").disabled = year === 1 && month === 0;
  $("calendar-next").disabled = year === 9999 && month === 11;
  const leading = (calendarMonth.getDay() + 6) % 7;
  const cells = Array.from({ length: leading }, () => document.createElement("span"));
  const days = calendarDate(year, month + 1, 0).getDate();
  const selected = calendarDayKey(calendarSelection);
  for (let number = 1; number <= days; number++) {
    const date = calendarDate(year, month, number);
    const key = calendarDayKey(date);
    const { chapters, time, streak } = calendarDayActivity(date);
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = number;
    button.setAttribute("aria-label", `${calendarDateFormat.format(date)}, ${chapters.length} chapters read, ${durationLabel(time)} reading time`);
    button.setAttribute("aria-pressed", String(key === selected));
    if (key === today) button.setAttribute("aria-current", "date");
    if (streak) button.dataset.read = "";
    if (time) button.dataset.timed = "";
    button.onclick = () => {
      calendarSelection = date;
      renderCalendarMonth(true);
    };
    cells.push(button);
  }
  $("calendar-days").replaceChildren(...cells);
  renderCalendarDay();
  if (focusDay) $("calendar-days").querySelector('[aria-pressed="true"]')?.focus({ preventScroll: true });
}

function goToCalendarMonth(year, month) {
  calendarMonth = calendarDate(year, month);
  const now = new Date();
  calendarSelection = now.getFullYear() === calendarMonth.getFullYear() &&
    now.getMonth() === calendarMonth.getMonth() ? now : calendarMonth;
  renderCalendarMonth();
}

if (calendarDialog) {
  const monthName = new Intl.DateTimeFormat(undefined, { month: "long" });
  const weekdayName = new Intl.DateTimeFormat(undefined, { weekday: "short" });
  for (let month = 0; month < 12; month++) {
    document.getElementById("calendar-month").add(new Option(monthName.format(calendarDate(2024, month)), month));
  }
  for (let day = 1; day <= 7; day++) {
    const label = document.createElement("span");
    label.textContent = weekdayName.format(calendarDate(2024, 0, day));
    document.getElementById("calendar-weekdays").append(label);
  }
  document.getElementById("open-calendar").onclick = () => {
    const now = new Date();
    goToCalendarMonth(now.getFullYear(), now.getMonth());
    calendarDialog.showModal();
    $("calendar-days").querySelector('[aria-pressed="true"]')?.focus({ preventScroll: true });
  };
  document.getElementById("calendar-previous").onclick = () =>
    goToCalendarMonth(calendarMonth.getFullYear(), calendarMonth.getMonth() - 1);
  document.getElementById("calendar-next").onclick = () =>
    goToCalendarMonth(calendarMonth.getFullYear(), calendarMonth.getMonth() + 1);
  document.getElementById("calendar-today").onclick = () => {
    const now = new Date();
    goToCalendarMonth(now.getFullYear(), now.getMonth());
  };
  document.getElementById("calendar-jump").onsubmit = event => {
    event.preventDefault();
    goToCalendarMonth($("calendar-year").valueAsNumber, Number($("calendar-month").value));
  };
}
