const MINOT_TZ = "America/Chicago";

const state = {
  data: null,
  events: [],
  scope: "all",          // all | on-base | off-base
  query: "",
  spotRange: "today",    // today | tomorrow | weekend | week
  calMonth: null,        // { year, month }
  selectedDate: null,    // YYYY-MM-DD
  category: "all",
  source: "all",
  categoryLimit: 24,
};

const els = {
  heroEl: document.getElementById("top"),
  heroWeatherFx: document.getElementById("hero-weather-fx"),
  heroWeatherPill: document.getElementById("hero-weather-pill"),
  statToday: document.getElementById("stat-today"),
  statWeekend: document.getElementById("stat-weekend"),
  statOnBase: document.getElementById("stat-onbase"),
  statFree: document.getElementById("stat-free"),
  heroStats: document.getElementById("hero-stats"),
  syncStamp: document.getElementById("sync-stamp"),
  statusDot: document.getElementById("status-dot"),
  scopeFilter: document.getElementById("scope-filter"),
  searchInput: document.getElementById("search-input"),
  btnClearSearch: document.getElementById("btn-clear-search"),
  searchResultsSection: document.getElementById("search-results-section"),
  searchResultsTitle: document.getElementById("search-results-title"),
  searchResultsSub: document.getElementById("search-results-sub"),
  searchResultsGrid: document.getElementById("search-results-grid"),
  btnExitSearch: document.getElementById("btn-exit-search"),

  todayHeading: document.getElementById("today-heading"),
  todayDateSub: document.getElementById("today-date-sub"),
  spotlightTabs: document.getElementById("spotlight-tabs"),
  spotlightFeed: document.getElementById("spotlight-feed"),
  onbaseShelf: document.getElementById("onbase-shelf"),
  upnextShelf: document.getElementById("upnext-shelf"),

  calMonthLabel: document.getElementById("cal-month-label"),
  calGrid: document.getElementById("cal-grid"),
  calPrev: document.getElementById("cal-prev"),
  calNext: document.getElementById("cal-next"),
  calTodayBtn: document.getElementById("cal-today-btn"),
  calSelectedHeader: document.getElementById("cal-selected-header"),
  calSelectedList: document.getElementById("cal-selected-list"),

  sourceSelect: document.getElementById("source-select"),
  btnResetCat: document.getElementById("btn-reset-cat"),
  categoryGrid: document.getElementById("category-grid"),
  catResultsHeading: document.getElementById("cat-results-heading"),
  catResultsCount: document.getElementById("cat-results-count"),
  categoryFeed: document.getElementById("category-feed"),
  loadMoreWrap: document.getElementById("load-more-wrap"),
  btnLoadMore: document.getElementById("btn-load-more"),

  eventModal: document.getElementById("event-modal"),
  modalBanner: document.getElementById("modal-banner"),
  modalBadges: document.getElementById("modal-badges"),
  modalTitle: document.getElementById("modal-title"),
  modalMeta: document.getElementById("modal-meta"),
  modalDesc: document.getElementById("modal-desc"),
  modalSourceLink: document.getElementById("modal-source-link"),
  modalShareBtn: document.getElementById("modal-share-btn"),
  modalGcalLink: document.getElementById("modal-gcal-link"),
  modalIcsBtn: document.getElementById("modal-ics-btn"),
  modalClose: document.getElementById("modal-close"),
  appModal: document.getElementById("app-modal"),
  holidayModal: document.getElementById("holiday-modal"),
  holidayModalTitle: document.getElementById("holiday-modal-title"),
  holidayModalBody: document.getElementById("holiday-modal-body"),
  holidayModalLink: document.getElementById("holiday-modal-link"),
  fssHolidayBanner: document.getElementById("fss-holiday-banner"),
  btnAppGuide: document.getElementById("btn-app-guide"),
  mobileInstallBar: document.getElementById("mobile-install-bar"),
  btnBarInstall: document.getElementById("btn-bar-install"),
  btnBarDismiss: document.getElementById("btn-bar-dismiss"),
  nativeInstallWrap: document.getElementById("native-install-wrap"),
  btnNativeInstall: document.getElementById("btn-native-install"),
  appOsTabs: document.getElementById("app-os-tabs"),
  stepsIos: document.getElementById("steps-ios"),
  stepsAndroid: document.getElementById("steps-android"),
  subscribeModal: document.getElementById("subscribe-modal"),
  sourcesModal: document.getElementById("sources-modal"),
  sourcesMeta: document.getElementById("sources-meta"),
  sourcesList: document.getElementById("sources-list"),
  btnSubscribe: document.getElementById("btn-subscribe"),
  btnSources: document.getElementById("btn-sources"),
  btnTheme: document.getElementById("btn-theme"),
  iconMoon: document.getElementById("icon-moon"),
  iconSun: document.getElementById("icon-sun"),
};

/* ---------- Category Icons ---------- */

const CATEGORY_META = {
  all: {
    label: "All Upcoming",
    tileClass: "",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>`,
  },
  "Shooting Sports": {
    label: "Shooting Sports",
    tileClass: "tile-shooting",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="22"/><line x1="2" y1="12" x2="5" y2="12"/><line x1="19" y1="12" x2="22" y2="12"/></svg>`,
  },
  Free: {
    label: "Free Events",
    tileClass: "tile-free",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>`,
  },
  Sports: {
    label: "Sports",
    tileClass: "tile-sports",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/><path d="M18.4 5.6L5.6 18.4"/></svg>`,
  },
  Fitness: {
    label: "Fitness",
    tileClass: "tile-fitness",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
  },
  "Food & Social": {
    label: "Food & Social",
    tileClass: "",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8h1a4 4 0 0 1 0 8h-1"/><path d="M2 8h16v9a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V8z"/><line x1="6" y1="1" x2="6" y2="4"/><line x1="10" y1="1" x2="10" y2="4"/><line x1="14" y1="1" x2="14" y2="4"/></svg>`,
  },
  "Outdoors & Rec": {
    label: "Outdoors & Rec",
    tileClass: "tile-fitness",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 20 12 4 21 20 3 20"/></svg>`,
  },
  "Arts & Music": {
    label: "Arts & Music",
    tileClass: "",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>`,
  },
  "Family & Kids": {
    label: "Family & Kids",
    tileClass: "",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`,
  },
  "Community & Fair": {
    label: "Community & Fair",
    tileClass: "",
    icon: `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l19-9-9 19-2-8-8-2z"/></svg>`,
  },
};

/* ---------- Date helpers (anchored to Minot Central Time) ---------- */

function getMinotTodayStr() {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: MINOT_TZ,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
}

function addDays(ymd, days) {
  const [y, m, d] = ymd.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + days)).toISOString().slice(0, 10);
}

function getWeekday(ymd) {
  const [y, m, d] = ymd.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).getUTCDay();
}

function getWeekendRange(todayStr) {
  const dow = getWeekday(todayStr);
  if (dow === 0) return [todayStr, todayStr];
  if (dow === 6) return [todayStr, addDays(todayStr, 1)];
  if (dow === 5) return [todayStr, addDays(todayStr, 2)];
  const daysUntilFri = 5 - dow;
  return [addDays(todayStr, daysUntilFri), addDays(todayStr, daysUntilFri + 2)];
}

function getMinotHourMinute(iso) {
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone: MINOT_TZ,
    hour12: false,
    hour: "2-digit",
    minute: "2-digit",
  }).formatToParts(new Date(iso));
  const h = Number(parts.find((p) => p.type === "hour")?.value || 0) % 24;
  const m = Number(parts.find((p) => p.type === "minute")?.value || 0);
  return h * 60 + m;
}

function getEventTimeStatus(ev) {
  const todayStr = getMinotTodayStr();
  if (ev.date !== todayStr || ev.all_day) return "upcoming";
  const nowMs = Date.now();
  const startMs = new Date(ev.start).getTime();
  const endMs = ev.end ? new Date(ev.end).getTime() : startMs + 2 * 60 * 60 * 1000;
  if (nowMs >= startMs && nowMs < endMs) return "live";
  if (nowMs >= endMs) return "ended";
  return "upcoming";
}

function isTonightEvent(ev, todayStr) {
  if (ev.date !== todayStr) return false;
  if (ev.all_day) return false;
  const startMins = getMinotHourMinute(ev.start);
  if (startMins >= 17 * 60) return true;
  if (ev.end && ev.end.slice(0, 10) === todayStr) {
    const endMins = getMinotHourMinute(ev.end);
    if (endMins >= 18 * 60) return true;
  }
  return false;
}

function formatDayHeading(ymd, todayStr) {
  const [y, m, d] = ymd.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
  const full = new Intl.DateTimeFormat("en-US", {
    timeZone: "UTC",
    weekday: "long",
    month: "short",
    day: "numeric",
  }).format(dt);
  if (ymd === todayStr) return `Today · ${full}`;
  if (ymd === addDays(todayStr, 1)) return `Tomorrow · ${full}`;
  return full;
}

function formatShortDate(ymd, todayStr) {
  if (ymd === todayStr) return "Today";
  if (ymd === addDays(todayStr, 1)) return "Tomorrow";
  const [y, m, d] = ymd.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
  return new Intl.DateTimeFormat("en-US", {
    timeZone: "UTC",
    weekday: "short",
    month: "short",
    day: "numeric",
  }).format(dt);
}

function formatTimeRange(ev) {
  if (ev.all_day) return "All Day";
  const start = new Date(ev.start);
  const fmt = new Intl.DateTimeFormat("en-US", {
    timeZone: MINOT_TZ,
    hour: "numeric",
    minute: "2-digit",
  });
  const s = fmt.format(start);
  if (!ev.end) return `${s} CT`;
  const sameDay = ev.start.slice(0, 10) === ev.end.slice(0, 10);
  if (!sameDay) return `${s} CT`;
  const e = fmt.format(new Date(ev.end));
  return s === e ? `${s} CT` : `${s} – ${e} CT`;
}

function formatFullDateTime(ev) {
  const start = new Date(ev.start);
  const datePart = new Intl.DateTimeFormat("en-US", {
    timeZone: MINOT_TZ,
    weekday: "long",
    month: "long",
    day: "numeric",
    year: "numeric",
  }).format(start);
  return `${datePart} · ${formatTimeRange(ev)}`;
}

function formatSyncTimestamp(iso) {
  if (!iso) return "Auto-updated every 6 hrs";
  const formatted = new Intl.DateTimeFormat("en-US", {
    timeZone: MINOT_TZ,
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(iso));
  return `Synced ${formatted} CT`;
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeUrl(raw, { requireHttps = false } = {}) {
  if (!raw || typeof raw !== "string") return "";
  try {
    const u = new URL(raw.trim(), window.location.href);
    const allowed = requireHttps ? ["https:"] : ["https:", "http:"];
    if (!allowed.includes(u.protocol)) return "";
    if (u.username || u.password) return "";
    return u.href;
  } catch {
    return "";
  }
}

/* ---------- Calendar Export Helpers ---------- */

function toGCalStamp(iso, allDay, addDay = false) {
  if (allDay) {
    const ymd = iso.slice(0, 10);
    return (addDay ? addDays(ymd, 1) : ymd).replace(/-/g, "");
  }
  return new Date(iso).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
}

function buildGoogleCalendarUrl(ev) {
  const startStr = toGCalStamp(ev.start, ev.all_day, false);
  const endIso = ev.end || new Date(new Date(ev.start).getTime() + 2 * 60 * 60 * 1000).toISOString();
  const endStr = toGCalStamp(endIso, ev.all_day, true);
  const loc = [ev.venue, ev.address].filter(Boolean).join(", ");
  const details = [ev.description, `Source: ${ev.source_name}`, ev.url].filter(Boolean).join("\n\n");
  const params = new URLSearchParams({
    action: "TEMPLATE",
    text: (ev.scope === "on-base" ? "[MAFB] " : "") + ev.title,
    dates: `${startStr}/${endStr}`,
    location: loc,
    details,
  });
  return `https://calendar.google.com/calendar/render?${params.toString()}`;
}

function downloadSingleIcs(ev) {
  const escapeIcs = (s) =>
    String(s || "")
      .replace(/\\/g, "\\\\")
      .replace(/\r?\n/g, "\\n")
      .replace(/,/g, "\\,")
      .replace(/;/g, "\\;");

  const endIso = ev.end || new Date(new Date(ev.start).getTime() + 2 * 60 * 60 * 1000).toISOString();
  const startLine = ev.all_day
    ? `DTSTART;VALUE=DATE:${toGCalStamp(ev.start, true, false)}`
    : `DTSTART:${toGCalStamp(ev.start, false, false)}`;
  const endLine = ev.all_day
    ? `DTEND;VALUE=DATE:${toGCalStamp(endIso, true, true)}`
    : `DTEND:${toGCalStamp(endIso, false, false)}`;
  const loc = [ev.venue, ev.address].filter(Boolean).join(", ");
  const nowUtc = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");

  const lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Minot Events Hub//EN",
    "BEGIN:VEVENT",
    `UID:${ev.id}@minot-events-hub`,
    `DTSTAMP:${nowUtc}`,
    startLine,
    endLine,
    `SUMMARY:${escapeIcs((ev.scope === "on-base" ? "[MAFB] " : "") + ev.title)}`,
    loc ? `LOCATION:${escapeIcs(loc)}` : null,
    `DESCRIPTION:${escapeIcs([ev.description, `Source: ${ev.source_name}`, ev.url].filter(Boolean).join(" | "))}`,
    ev.url ? `URL:${ev.url}` : null,
    "END:VEVENT",
    "END:VCALENDAR",
  ].filter(Boolean);

  const blob = new Blob([lines.join("\r\n") + "\r\n"], { type: "text/calendar;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  const slug = ev.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "event";
  a.download = `${slug}.ics`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

/* ---------- Live Minot Weather (Hero-Only Subtle Sky Effects) ---------- */

const MINOT_WEATHER_URL =
  "https://api.open-meteo.com/v1/forecast?latitude=48.2325&longitude=-101.2963&current=temperature_2m,apparent_temperature,weather_code,is_day,wind_speed_10m&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FChicago";

const WEATHER_CACHE_KEY = "minot-events-wx-v3";
const WEATHER_CACHE_MS = 30 * 60 * 1000; // Ping Open-Meteo at most once every 30 min per browser

const WIND_GUST_SVG = `<svg viewBox="0 0 220 26" fill="none" stroke="rgba(224,242,254,0.75)" stroke-width="1.6" stroke-linecap="round"><path d="M6 16 Q72 15 142 13 Q178 12 194 9 Q204 7 202 3.5 Q200 1 193 2.5"/><path d="M36 22 Q104 22 172 20" stroke-opacity="0.48" stroke-width="1.2"/></svg>`;

const ICE_RIM_SVG = `<svg viewBox="0 0 1200 30" preserveAspectRatio="xMidYMin slice" fill="none"><path d="M0 0 H1200 V3 L1186 4 L1182 14 L1178 4 L1158 3 L1152 22 L1147 4 L1128 3 L1124 11 L1120 3 L1088 3 L1082 25 L1077 4 L1068 12 L1063 3 L1022 3 L1018 16 L1013 3 L976 3 L971 20 L966 4 L956 10 L952 3 L908 3 L903 15 L898 3 L854 3 L848 24 L843 4 L832 13 L828 3 L784 3 L780 14 L775 3 L732 3 L727 21 L722 4 L684 3 L680 11 L676 3 L632 3 L626 23 L621 4 L612 12 L608 3 L564 3 L560 15 L555 3 L508 3 L502 25 L497 4 L486 13 L482 3 L438 3 L434 12 L430 3 L386 3 L381 20 L376 4 L334 3 L330 14 L325 3 L278 3 L272 24 L267 4 L256 12 L252 3 L210 3 L206 16 L201 3 L156 3 L150 22 L145 4 L134 11 L130 3 L88 3 L83 18 L78 4 L44 3 L39 14 L35 3 L14 3 L10 10 L6 3 L0 3 Z" fill="rgba(186,230,253,0.42)"/><path d="M1152 22 L1150 3 L1154 3 Z M1082 25 L1080 3 L1084 3 Z M971 20 L969 3 L973 3 Z M848 24 L846 3 L850 3 Z M727 21 L725 3 L729 3 Z M626 23 L624 3 L628 3 Z M502 25 L500 3 L504 3 Z M381 20 L379 3 L383 3 Z M272 24 L270 3 L274 3 Z M150 22 L148 3 L152 3 Z M83 18 L81 3 L85 3 Z" fill="rgba(255,255,255,0.52)"/><rect x="0" y="0" width="1200" height="2.5" fill="rgba(240,249,255,0.55)"/></svg>`;

const ICE_CRYSTAL_SVG = `<svg viewBox="0 0 48 48" fill="none" stroke="rgba(224,242,254,0.85)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><g transform="translate(24 24)"><path d="M0 -19 V19 M-16.5 -9.5 L16.5 9.5 M16.5 -9.5 L-16.5 9.5"/><path d="M-4 -14 L0 -10 L4 -14 M-4 14 L0 10 L4 14"/><path d="M-13.5 -3.5 L-8.7 -5 L-10.2 -9.8 M13.5 3.5 L8.7 5 L10.2 9.8"/><path d="M13.5 -3.5 L8.7 -5 L10.2 -9.8 M-13.5 3.5 L-8.7 5 L-10.2 9.8"/><polygon points="0,-5.5 4.8,-2.8 4.8,2.8 0,5.5 -4.8,2.8 -4.8,-2.8" fill="rgba(224,242,254,0.22)"/></g></svg>`;

function mapWmoWeather(code, isDay) {
  const c = Number(code);
  if ([71, 73, 75, 77, 85, 86].includes(c)) {
    const label = c === 75 || c === 86 ? "Heavy Snow" : "Snow";
    return { theme: isDay ? "snow-day" : "snow-night", label, icon: "❄" };
  }
  if ([95, 96, 99].includes(c)) {
    return { theme: isDay ? "storm-day" : "storm-night", label: "Storms", icon: "⛈" };
  }
  if ([51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82].includes(c)) {
    const label = c >= 51 && c <= 57 ? "Drizzle" : "Rain";
    return { theme: isDay ? "rain-day" : "rain-night", label, icon: "🌧" };
  }
  if ([45, 48].includes(c)) {
    return { theme: isDay ? "fog-day" : "fog-night", label: "Fog", icon: "🌫" };
  }
  if ([2, 3].includes(c)) {
    const label = c === 3 ? "Cloudy" : "Partly Cloudy";
    return isDay
      ? { theme: "cloudy-day", label, icon: "⛅" }
      : { theme: "cloudy-night", label, icon: "☁" };
  }
  return isDay
    ? { theme: "clear-day", label: "Sunny", icon: "☀" }
    : { theme: "clear-night", label: "Clear Night", icon: "☾" };
}

function renderHeroWeatherParticles(theme, temp = null, wind = null) {
  if (!els.heroWeatherFx) return;
  els.heroWeatherFx.innerHTML = "";
  const isPrecip = theme.startsWith("snow") || theme.startsWith("rain") || theme.startsWith("storm");
  const isFrosty = Number.isFinite(temp) && temp <= 32 && !isPrecip;
  const isWindy = Number.isFinite(wind) && wind >= 18;

  if (els.heroEl) {
    els.heroEl.dataset.weather = theme;
    els.heroEl.dataset.frost = isFrosty ? "true" : "false";
    els.heroEl.dataset.wind = isWindy ? "true" : "false";
  }

  const frag = document.createDocumentFragment();

  if (theme === "snow-day" || theme === "snow-night") {
    const count = isWindy ? 52 : 42;
    for (let i = 0; i < count; i++) {
      const d = document.createElement("span");
      d.className = "wx-flake";
      const size = i % 3 === 0 ? 5.5 : 2.5 + ((i * 5) % 3);
      d.style.width = `${size}px`;
      d.style.height = `${size}px`;
      d.style.left = `${(i * 2.45 + (i % 4) * 1.1) % 100}%`;
      d.style.animationDuration = isWindy
        ? `${2.4 + (i % 5) * 0.45}s`
        : `${5.5 + (i % 7) * 1.1}s`;
      d.style.animationDelay = `${-((i * 0.7) % 8)}s`;
      d.style.setProperty(
        "--wx-drift",
        isWindy ? `${135 + (i % 5) * 28}px` : `${(i % 2 === 0 ? 1 : -1) * (20 + (i % 5) * 10)}px`
      );
      d.style.setProperty("--wx-op", `${0.46 + (i % 4) * 0.15}`);
      frag.appendChild(d);
    }
  } else if (
    theme === "rain-day" ||
    theme === "rain-night" ||
    theme === "storm-day" ||
    theme === "storm-night"
  ) {
    const isStorm = theme.startsWith("storm");
    if (isStorm) {
      const bolt = document.createElement("span");
      bolt.className = "wx-lightning";
      frag.appendChild(bolt);
    }
    const count = isStorm ? 56 : 46;
    const hardWind = isWindy || isStorm;
    for (let i = 0; i < count; i++) {
      const d = document.createElement("span");
      d.className = "wx-drop";
      d.style.left = `${(i * 2.25) % 108}%`;
      d.style.animationDuration = hardWind
        ? `${0.48 + (i % 5) * 0.08}s`
        : `${0.68 + (i % 6) * 0.12}s`;
      d.style.animationDelay = `${-((i * 0.17) % 1.2)}s`;
      if (hardWind) {
        d.style.setProperty("--wx-rain-deg", "25deg");
        d.style.setProperty("--wx-rain-x", "-135px");
      }
      frag.appendChild(d);
    }
  } else if (theme === "fog-day" || theme === "fog-night") {
    if (theme === "fog-night") {
      const moon = document.createElement("span");
      moon.className = "wx-moon wx-moon-dim";
      frag.appendChild(moon);
    }
    for (let i = 0; i < 4; i++) {
      const f = document.createElement("span");
      f.className = theme === "fog-night" ? "wx-fog-bank wx-fog-night" : "wx-fog-bank";
      f.style.top = `${8 + i * 24}%`;
      f.style.animationDuration = `${11 + i * 4}s`;
      f.style.animationDelay = `${-(i * 3)}s`;
      frag.appendChild(f);
    }
  } else if (theme === "clear-night") {
    const moon = document.createElement("span");
    moon.className = "wx-moon";
    frag.appendChild(moon);
    for (let i = 0; i < 38; i++) {
      const d = document.createElement("span");
      d.className = "wx-star";
      const size = i % 7 === 0 ? 3.4 : 1.5 + (i % 3) * 0.7;
      d.style.width = `${size}px`;
      d.style.height = `${size}px`;
      d.style.left = `${(i * 11.3 + 3) % 95}%`;
      d.style.top = `${(i * 17.7 + 6) % 78}%`;
      d.style.animationDuration = `${2.4 + (i % 5) * 1.1}s`;
      d.style.animationDelay = `${-((i * 0.7) % 5)}s`;
      frag.appendChild(d);
    }
  } else if (theme === "cloudy-night") {
    const moon = document.createElement("span");
    moon.className = "wx-moon wx-moon-dim";
    frag.appendChild(moon);
    const cover = document.createElement("span");
    cover.className = "wx-cloud-cover wx-cloud-night";
    frag.appendChild(cover);
    for (let i = 0; i < 14; i++) {
      const d = document.createElement("span");
      d.className = "wx-star";
      d.style.width = "2px";
      d.style.height = "2px";
      d.style.left = `${(i * 15.1 + 5) % 88}%`;
      d.style.top = `${(i * 19.3 + 8) % 62}%`;
      d.style.animationDuration = `${3.5 + (i % 4)}s`;
      d.style.animationDelay = `${-(i * 0.8)}s`;
      frag.appendChild(d);
    }
    for (let i = 0; i < 4; i++) {
      const c = document.createElement("span");
      c.className = "wx-cloud wx-cloud-dark";
      c.style.width = `${260 + i * 75}px`;
      c.style.height = `${84 + i * 20}px`;
      c.style.top = `${10 + i * 19}%`;
      c.style.left = "0";
      c.style.animationDuration = `${(isWindy ? 12 : 24) + i * 6}s`;
      c.style.animationDelay = `${-(i * 5)}s`;
      frag.appendChild(c);
    }
  } else if (theme === "clear-day") {
    const halo = document.createElement("span");
    halo.className = "wx-sun-halo";
    frag.appendChild(halo);
    const sun = document.createElement("span");
    sun.className = "wx-sun";
    frag.appendChild(sun);
  } else if (theme === "cloudy-day") {
    const halo = document.createElement("span");
    halo.className = "wx-sun-halo";
    frag.appendChild(halo);
    const sun = document.createElement("span");
    sun.className = "wx-sun wx-sun-dim";
    frag.appendChild(sun);
    const cover = document.createElement("span");
    cover.className = "wx-cloud-cover";
    frag.appendChild(cover);
    for (let i = 0; i < 4; i++) {
      const c = document.createElement("span");
      c.className = "wx-cloud";
      c.style.width = `${270 + i * 70}px`;
      c.style.height = `${86 + i * 18}px`;
      c.style.top = `${8 + i * 18}%`;
      c.style.left = "0";
      c.style.animationDuration = `${(isWindy ? 12 : 24) + i * 6}s`;
      c.style.animationDelay = `${-(i * 5)}s`;
      frag.appendChild(c);
    }
  }

  // Add sweeping North Dakota wind gust ribbons whenever wind >= 18 mph
  if (isWindy) {
    const gustCount = wind >= 28 ? 9 : 6;
    for (let i = 0; i < gustCount; i++) {
      const w = document.createElement("span");
      w.className = "wx-wind-gust";
      w.style.top = `${12 + (i * 13) % 72}%`;
      w.style.width = `${170 + (i % 4) * 45}px`;
      w.style.animationDuration = `${(wind >= 28 ? 2.4 : 3.4) + (i % 4) * 0.7}s`;
      w.style.animationDelay = `${-(i * 0.9)}s`;
      w.style.setProperty("--wx-wind-op", `${0.34 + (i % 3) * 0.14}`);
      w.innerHTML = WIND_GUST_SVG;
      frag.appendChild(w);
    }
  }

  // Add translucent ice-frost top rim, upper frosted corners & ice crystals whenever <= 32°F
  if (isFrosty) {
    const icicles = document.createElement("span");
    icicles.className = "wx-icicle-strip";
    icicles.innerHTML = ICE_RIM_SVG;
    frag.appendChild(icicles);

    ["wx-ice-tl", "wx-ice-tr"].forEach((pos) => {
      const bloom = document.createElement("span");
      bloom.className = `wx-ice-bloom ${pos}`;
      frag.appendChild(bloom);
    });

    const crystals = [
      { left: "1.4%", top: "14px", size: 28, delay: 0 },
      { left: "4.6%", top: "52px", size: 17, delay: -1.8 },
      { left: "94.5%", top: "16px", size: 22, delay: -2.9 },
      { left: "96.8%", top: "52px", size: 15, delay: -1.1 },
    ];
    crystals.forEach((c) => {
      const el = document.createElement("span");
      el.className = "wx-ice-crystal";
      el.style.left = c.left;
      el.style.top = c.top;
      el.style.width = `${c.size}px`;
      el.style.height = `${c.size}px`;
      el.style.animationDelay = `${c.delay}s`;
      el.innerHTML = ICE_CRYSTAL_SVG;
      frag.appendChild(el);
    });

    for (let i = 0; i < 12; i++) {
      const g = document.createElement("span");
      g.className = "wx-frost-glint";
      g.style.left = `${(i * 8.4 + 3) % 95}%`;
      g.style.top = `${4 + (i % 5) * 4.5}%`;
      g.style.animationDuration = `${2.2 + (i % 4) * 0.9}s`;
      g.style.animationDelay = `${-((i * 0.6) % 4)}s`;
      frag.appendChild(g);
    }
  }

  els.heroWeatherFx.appendChild(frag);
}

function renderWeatherPill({ icon, temp, label, feels, wind }) {
  if (!els.heroWeatherPill) return;
  const windHtml =
    Number.isFinite(wind) && wind >= 15
      ? ` <span class="wx-wind">&middot; ${wind >= 25 ? "Windy" : "Wind"} ${Math.round(wind)} mph</span>`
      : "";
  const feelsHtml =
    Number.isFinite(feels) && Math.abs(feels - temp) >= 3
      ? ` <span class="wx-feels">&middot; Feels ${Math.round(feels)}&deg;F</span>`
      : "";
  els.heroWeatherPill.innerHTML = `<span aria-hidden="true">${esc(icon)}</span><span>${Math.round(temp)}&deg;F &middot; ${esc(label)}</span>${windHtml}${feelsHtml}`;
  els.heroWeatherPill.classList.remove("hidden");
}

async function initMinotWeather() {
  let liveWx = null;

  try {
    const cached = JSON.parse(localStorage.getItem(WEATHER_CACHE_KEY) || "null");
    if (cached && Date.now() - cached.ts < WEATHER_CACHE_MS) {
      liveWx = cached.wx;
    }
  } catch {
    // ignore storage errors
  }

  if (!liveWx) {
    try {
      const resp = await fetch(MINOT_WEATHER_URL);
      if (resp.ok) {
        const json = await resp.json();
        const cur = json && json.current;
        if (cur && Number.isFinite(cur.temperature_2m)) {
          const mapped = mapWmoWeather(cur.weather_code, Boolean(cur.is_day));
          liveWx = {
            theme: mapped.theme,
            icon: mapped.icon,
            label: mapped.label,
            temp: cur.temperature_2m,
            feels: cur.apparent_temperature,
            wind: cur.wind_speed_10m,
          };
          try {
            localStorage.setItem(WEATHER_CACHE_KEY, JSON.stringify({ ts: Date.now(), wx: liveWx }));
          } catch {
            // ignore quota errors
          }
        }
      }
    } catch {
      // Silently fall back to default hero sky
    }
  }

  if (liveWx) {
    renderHeroWeatherParticles(liveWx.theme, liveWx.temp, liveWx.wind);
    renderWeatherPill(liveWx);
  } else {
    renderHeroWeatherParticles("clear-night", null, null);
  }
}

/* ---------- Theme ---------- */

function initTheme() {
  const saved = localStorage.getItem("minot-events-theme");
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (prefersDark ? "dark" : "light"));

  els.btnTheme.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("minot-events-theme", next);
    applyTheme(next);
  });
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const isDark = theme === "dark";
  els.iconMoon.classList.toggle("hidden", isDark);
  els.iconSun.classList.toggle("hidden", !isDark);
}

/* ---------- Core Scope + Search Filtering ---------- */

function sortDayOnBaseFirst(events) {
  return [...events].sort((a, b) => {
    if (a.date !== b.date) return a.date.localeCompare(b.date);
    if (a.scope !== b.scope) return a.scope === "on-base" ? -1 : 1;
    return a.start.localeCompare(b.start);
  });
}

function getScopedEvents() {
  const todayStr = getMinotTodayStr();
  const filtered = state.events.filter((ev) => {
    if (ev.date < todayStr) return false;
    if (state.scope !== "all" && ev.scope !== state.scope) return false;
    return true;
  });
  return sortDayOnBaseFirst(filtered);
}

function matchesSearch(ev, q) {
  if (!q) return true;
  const hay = [
    ev.title,
    ev.venue,
    ev.address,
    ev.description,
    ev.source_name,
    ...(ev.categories || []),
  ]
    .join(" ")
    .toLowerCase();
  return hay.includes(q);
}

/* ---------- Card Templates ---------- */

const BASE_ACCESS_ICON = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`;

function renderBadgesHtml(ev, includeScope = true) {
  const parts = [];
  if (ev.scope === "on-base") {
    parts.push(`<span class="badge badge-base" title="Valid DoD ID required for base access">${BASE_ACCESS_ICON}DoD ID Required</span>`);
  } else if (includeScope) {
    parts.push(`<span class="badge badge-community">Minot</span>`);
  }
  for (const cat of ev.categories || []) {
    if (cat === "Free") parts.push(`<span class="badge badge-free">Free</span>`);
    else parts.push(`<span class="badge badge-neutral">${esc(cat)}</span>`);
  }
  if (ev.cost && ev.cost.toLowerCase() !== "free") {
    parts.push(`<span class="badge badge-neutral">${esc(ev.cost)}</span>`);
  }
  return parts.slice(0, 4).join("");
}

function getFallbackTheme(ev) {
  const cats = ev.categories || [];
  if (cats.includes("Shooting Sports")) return { cls: "theme-shooting", icon: CATEGORY_META["Shooting Sports"].icon };
  if (ev.scope === "on-base") return { cls: "theme-base", icon: `<svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.5l2.7 5.7 6.3.8-4.6 4.4 1.2 6.2L12 16.6 6.4 19.6l1.2-6.2L3 9l6.3-.8L12 2.5z"/></svg>` };
  if (cats.includes("Sports")) return { cls: "theme-sports", icon: CATEGORY_META.Sports.icon };
  if (cats.includes("Family & Kids")) return { cls: "theme-family", icon: CATEGORY_META["Family & Kids"].icon };
  return { cls: "theme-community", icon: CATEGORY_META["Community & Fair"].icon };
}

function renderSpotlightCard(ev, todayStr, showDateChip = false) {
  const scopeClass = ev.scope === "on-base" ? "on-base" : "off-base";
  const scopeLabel = ev.scope === "on-base" ? "Minot AFB" : "Minot";
  const venueText = ev.venue || (ev.scope === "on-base" ? "Minot AFB" : "Minot, ND");
  const fb = getFallbackTheme(ev);
  const status = getEventTimeStatus(ev);
  const liveBadge = status === "live" ? `<span class="live-pill">Happening Now</span>` : "";

  const safeImg = safeUrl(ev.image, { requireHttps: true });
  const mediaHtml = safeImg
    ? `
      <div class="card-media" data-fallback-cls="${fb.cls}">
        <img src="${esc(safeImg)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-card-img="1" />
        <div class="media-overlay-badges">
          <div class="media-left-group">
            <span class="media-time-pill">${esc(formatTimeRange(ev))}</span>
            ${liveBadge}
          </div>
          <span class="media-scope-pill ${scopeClass}">${scopeLabel}</span>
        </div>
      </div>
    `
    : `
      <div class="card-media-fallback ${fb.cls}">
        <div class="media-overlay-badges">
          <div class="media-left-group">
            <span class="media-time-pill">${esc(formatTimeRange(ev))}</span>
            ${liveBadge}
          </div>
          <span class="media-scope-pill ${scopeClass}">${scopeLabel}</span>
        </div>
        <div class="fallback-icon" aria-hidden="true">${fb.icon}</div>
      </div>
    `;

  return `
    <article class="event-card" data-event-id="${esc(ev.id)}" tabindex="0" role="button" aria-label="${esc(ev.title)}">
      ${mediaHtml}
      <div class="card-body">
        ${showDateChip ? `<div class="card-date-chip">${esc(formatShortDate(ev.date, todayStr))}</div>` : ""}
        <h3 class="card-title">${esc(ev.title)}</h3>
        <div class="card-venue">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
          <span>${esc(venueText)}</span>
        </div>
        ${ev.description ? `<p class="card-desc">${esc(ev.description)}</p>` : ""}
        <div class="card-badges">${renderBadgesHtml(ev, false)}</div>
        <div class="card-footer">
          <span class="card-source">${esc(ev.source_name)}</span>
          <span class="card-cta">Details &rarr;</span>
        </div>
      </div>
    </article>
  `;
}

function renderCompactCard(ev) {
  const accent = ev.scope === "on-base" ? "scope-on-base" : "scope-off-base";
  const venueText = ev.venue || (ev.scope === "on-base" ? "Minot AFB" : "Minot, ND");
  return `
    <article class="compact-card ${accent}" data-event-id="${esc(ev.id)}" tabindex="0" role="button" aria-label="${esc(ev.title)}">
      <div class="compact-top">
        <span class="compact-time">${esc(formatTimeRange(ev))}</span>
        <div class="card-badges">${renderBadgesHtml(ev, true)}</div>
      </div>
      <h4 class="compact-title">${esc(ev.title)}</h4>
      <div class="compact-meta">
        <span>${esc(venueText)}</span>
        <strong>${esc(ev.source_name)}</strong>
      </div>
    </article>
  `;
}

/* ---------- Hero Stats & Search Results ---------- */

function renderHeroStats() {
  const todayStr = getMinotTodayStr();
  const [wkndStart, wkndEnd] = getWeekendRange(todayStr);
  const upcoming = state.events.filter((e) => e.date >= todayStr);

  els.statToday.textContent = upcoming.filter((e) => e.date === todayStr).length;
  els.statWeekend.textContent = upcoming.filter((e) => e.date >= wkndStart && e.date <= wkndEnd).length;
  els.statOnBase.textContent = upcoming.filter((e) => e.scope === "on-base").length;
  els.statFree.textContent = upcoming.filter((e) => (e.categories || []).includes("Free")).length;
}

function renderSearchOverlay() {
  const q = state.query.trim().toLowerCase();
  els.btnClearSearch.classList.toggle("hidden", !q);
  if (!q) {
    els.searchResultsSection.classList.add("hidden");
    return;
  }

  const todayStr = getMinotTodayStr();
  const matches = getScopedEvents().filter((ev) => matchesSearch(ev, q));
  els.searchResultsSection.classList.remove("hidden");
  els.searchResultsTitle.textContent = `Search: "${state.query.trim()}"`;
  els.searchResultsSub.textContent = `${matches.length} matching ${matches.length === 1 ? "event" : "events"}`;

  if (!matches.length) {
    els.searchResultsGrid.innerHTML = `
      <div class="empty-state empty-state-full">
        <p><strong>No events match "${esc(state.query.trim())}".</strong></p>
        <p>Try searching for "hockey", "skating", "trivia", "free", or switch to "All".</p>
      </div>
    `;
    return;
  }

  els.searchResultsGrid.innerHTML = matches
    .slice(0, 24)
    .map((ev) => renderSpotlightCard(ev, todayStr, true))
    .join("");
}

/* ---------- Section 1: Today's Events Spotlight ---------- */

function renderSpotlightSection() {
  const todayStr = getMinotTodayStr();
  const tomorrowStr = addDays(todayStr, 1);
  const [wkndStart, wkndEnd] = getWeekendRange(todayStr);
  const weekEnd = addDays(todayStr, 6);
  const scoped = getScopedEvents();

  let list = [];
  let heading = "Happening Today";
  let sub = formatDayHeading(todayStr, todayStr).replace(/^Today · /, "");
  let showDateChip = false;

  if (state.spotRange === "today") {
    list = scoped.filter((e) => e.date === todayStr);
  } else if (state.spotRange === "tonight") {
    heading = "Happening Tonight";
    sub = `${formatDayHeading(todayStr, todayStr).replace(/^Today · /, "")} · 5:00 PM+`;
    list = scoped.filter((e) => isTonightEvent(e, todayStr));
  } else if (state.spotRange === "tomorrow") {
    heading = "Happening Tomorrow";
    sub = formatDayHeading(tomorrowStr, todayStr).replace(/^Tomorrow · /, "");
    list = scoped.filter((e) => e.date === tomorrowStr);
  } else if (state.spotRange === "weekend") {
    heading = "This Weekend";
    sub = `${formatShortDate(wkndStart, todayStr)} – ${formatShortDate(wkndEnd, todayStr)}`;
    list = scoped.filter((e) => e.date >= wkndStart && e.date <= wkndEnd);
    showDateChip = true;
  } else {
    heading = "Next 7 Days";
    sub = "Everything coming up this week across Minot AFB & Minot";
    list = scoped.filter((e) => e.date >= todayStr && e.date <= weekEnd);
    showDateChip = true;
  }

  els.todayHeading.textContent = heading;

  // Smart time awareness on Today: separate active/upcoming from already-ended earlier events
  let activeList = list;
  let endedList = [];
  if (state.spotRange === "today") {
    activeList = list.filter((e) => getEventTimeStatus(e) !== "ended");
    endedList = list.filter((e) => getEventTimeStatus(e) === "ended");
    // Put live-now events right at the front within their scope
    activeList.sort((a, b) => {
      const aLive = getEventTimeStatus(a) === "live" ? 0 : 1;
      const bLive = getEventTimeStatus(b) === "live" ? 0 : 1;
      if (aLive !== bLive) return aLive - bLive;
      if (a.scope !== b.scope) return a.scope === "on-base" ? -1 : 1;
      return a.start.localeCompare(b.start);
    });
  }

  els.todayDateSub.textContent = `${sub} · ${activeList.length} ${activeList.length === 1 ? "event" : "events"}${endedList.length ? ` (${endedList.length} earlier)` : ""}`;

  if (activeList.length) {
    let html = `<div class="spotlight-grid">${activeList
      .map((ev) => renderSpotlightCard(ev, todayStr, showDateChip))
      .join("")}</div>`;
    if (endedList.length) {
      html += `
        <details class="earlier-today">
          <summary>Earlier Today (${endedList.length} already ended)</summary>
          <div class="spotlight-grid">${endedList.map((ev) => renderSpotlightCard(ev, todayStr, false)).join("")}</div>
        </details>
      `;
    }
    els.spotlightFeed.innerHTML = html;
  } else if (endedList.length) {
    els.spotlightFeed.innerHTML = `
      <div class="empty-state">
        <p><strong>Today's earlier events have wrapped up.</strong></p>
        <p>Check <strong>Tomorrow</strong> or <strong>This Weekend</strong> above to see what's coming up next.</p>
      </div>
      <details class="earlier-today">
        <summary>Earlier Today (${endedList.length} ended)</summary>
        <div class="spotlight-grid">${endedList.map((ev) => renderSpotlightCard(ev, todayStr, false)).join("")}</div>
      </details>
    `;
  } else {
    els.spotlightFeed.innerHTML = `
      <div class="empty-state">
        <p><strong>No ${state.scope === "on-base" ? "on-base " : state.scope === "off-base" ? "off-base " : ""}events listed for ${heading.toLowerCase()}.</strong></p>
        <p>Check "This Weekend" or "Next 7 Days" above, or explore the monthly calendar right below.</p>
      </div>
    `;
  }

  // Dedicated "On-Base This Week" spotlight strip for dorm Airmen when browsing "All"
  if (state.scope === "all" && state.spotRange === "today") {
    const onBaseWeek = state.events.filter(
      (e) => e.scope === "on-base" && e.date >= todayStr && e.date <= weekEnd
    );
    if (onBaseWeek.length) {
      els.onbaseShelf.classList.remove("hidden");
      els.onbaseShelf.innerHTML = `
        <div class="onbase-shelf-head">
          <div class="onbase-shelf-title">
            <span class="badge badge-base">${BASE_ACCESS_ICON}Minot AFB · DoD ID Required</span>
            <h3>On-Base This Week</h3>
            <span class="onbase-shelf-sub">${onBaseWeek.length} upcoming</span>
          </div>
          <button type="button" class="btn-link" id="btn-filter-onbase">See all On-Base &rarr;</button>
        </div>
        <div class="compact-grid">${onBaseWeek.slice(0, 6).map((ev) => {
          const venueText = ev.venue || "Minot AFB";
          return `
            <article class="compact-card scope-on-base" data-event-id="${esc(ev.id)}" tabindex="0" role="button" aria-label="${esc(ev.title)}">
              <div class="compact-top">
                <span class="compact-time">${esc(formatShortDate(ev.date, todayStr))} &middot; ${esc(formatTimeRange(ev))}</span>
                <div class="card-badges">${renderBadgesHtml(ev, false)}</div>
              </div>
              <h4 class="compact-title">${esc(ev.title)}</h4>
              <div class="compact-meta">
                <span>${esc(venueText)}</span>
                <strong>${esc(ev.source_name)}</strong>
              </div>
            </article>
          `;
        }).join("")}</div>
      `;
      const btnOnBase = document.getElementById("btn-filter-onbase");
      if (btnOnBase) btnOnBase.onclick = () => setScope("on-base");
    } else {
      els.onbaseShelf.classList.add("hidden");
    }
  } else {
    els.onbaseShelf.classList.add("hidden");
  }

  // If viewing Today and there are fewer than 4 events, automatically show an inviting "Up Next" shelf!
  if (state.spotRange === "today" && list.length < 4) {
    const nextUp = scoped.filter((e) => e.date > todayStr && e.date <= weekEnd).slice(0, 6);
    if (nextUp.length) {
      els.upnextShelf.classList.remove("hidden");
      els.upnextShelf.innerHTML = `
        <div class="upnext-header">
          <h3 class="upnext-title">Coming Up Next This Week</h3>
          <button type="button" class="btn-link" id="btn-see-week">View all Next 7 Days &rarr;</button>
        </div>
        <div class="spotlight-grid">${nextUp.map((ev) => renderSpotlightCard(ev, todayStr, true)).join("")}</div>
      `;
      const seeWeekBtn = document.getElementById("btn-see-week");
      if (seeWeekBtn) {
        seeWeekBtn.onclick = () => {
          setSpotlightTab("week");
        };
      }
      return;
    }
  }
  els.upnextShelf.classList.add("hidden");
}

function setSpotlightTab(range) {
  state.spotRange = range;
  els.spotlightTabs.querySelectorAll(".pill-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.spot === range);
  });
  renderSpotlightSection();
}

/* ---------- Section 2: Interactive Monthly Calendar ---------- */

function renderCalendarSection() {
  const todayStr = getMinotTodayStr();
  const scoped = getScopedEvents();

  const byDate = new Map();
  for (const ev of scoped) {
    if (!byDate.has(ev.date)) byDate.set(ev.date, []);
    byDate.get(ev.date).push(ev);
  }

  const { year, month } = state.calMonth;
  const firstOfMonth = new Date(Date.UTC(year, month, 1));
  els.calMonthLabel.textContent = new Intl.DateTimeFormat("en-US", {
    timeZone: "UTC",
    month: "long",
    year: "numeric",
  }).format(firstOfMonth);

  const startDow = firstOfMonth.getUTCDay();
  const daysInMonth = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  const totalCells = Math.ceil((startDow + daysInMonth) / 7) * 7;

  const cells = [];
  for (let i = 0; i < totalCells; i++) {
    const cellDate = new Date(Date.UTC(year, month, 1 - startDow + i));
    const ymd = cellDate.toISOString().slice(0, 10);
    const inMonth = cellDate.getUTCMonth() === month;
    const dayEvs = byDate.get(ymd) || [];

    const hasBase = dayEvs.some((e) => e.scope === "on-base");
    const hasCommunity = dayEvs.some((e) => e.scope === "off-base");

    const dots = [
      hasBase ? `<span class="cal-dot cal-dot-base" title="On-Base"></span>` : "",
      hasCommunity ? `<span class="cal-dot cal-dot-community" title="Off-Base"></span>` : "",
    ].join("");

    const classes = [
      "cal-cell",
      !inMonth ? "other-month" : "",
      ymd === todayStr ? "is-today" : "",
      ymd === state.selectedDate ? "selected" : "",
    ]
      .filter(Boolean)
      .join(" ");

    cells.push(`
      <button type="button" class="${classes}" data-cal-date="${ymd}">
        <span class="cal-day-num">${cellDate.getUTCDate()}</span>
        ${dots ? `<div class="cal-dots">${dots}</div>` : ""}
        ${dayEvs.length ? `<span class="cal-count">${dayEvs.length}</span>` : ""}
      </button>
    `);
  }

  els.calGrid.innerHTML = cells.join("");

  const sel = state.selectedDate || todayStr;
  const selEvents = byDate.get(sel) || [];
  els.calSelectedHeader.innerHTML = `
    <h3>${esc(formatDayHeading(sel, todayStr))}</h3>
    <span>${selEvents.length} ${selEvents.length === 1 ? "event" : "events"}</span>
  `;

  if (selEvents.length) {
    els.calSelectedList.innerHTML = selEvents.map(renderCompactCard).join("");
  } else {
    els.calSelectedList.innerHTML = `
      <div class="empty-state empty-state-compact">
        <p><strong>No events on this date.</strong></p>
        <p class="empty-sub">Tap any day with colored dots on the calendar to inspect its schedule.</p>
      </div>
    `;
  }
}

/* ---------- Section 3: Browse by Category ---------- */

function renderCategoriesSection() {
  const todayStr = getMinotTodayStr();
  const scoped = getScopedEvents().filter(
    (ev) => state.source === "all" || ev.source_id === state.source
  );

  // Count per category
  const counts = {};
  for (const ev of scoped) {
    for (const c of ev.categories || []) {
      counts[c] = (counts[c] || 0) + 1;
    }
  }

  const orderedKeys = [
    "all",
    "Free",
    "Sports",
    "Fitness",
    "Outdoors & Rec",
    "Food & Social",
    "Arts & Music",
    "Family & Kids",
    "Community & Fair",
    "Shooting Sports",
  ];

  els.categoryGrid.innerHTML = orderedKeys
    .map((key) => {
      const meta = CATEGORY_META[key] || { label: key, tileClass: "", icon: "" };
      const count = key === "all" ? scoped.length : counts[key] || 0;
      const active = state.category === key ? "active" : "";
      return `
        <button type="button" class="cat-tile ${meta.tileClass} ${active}" data-cat="${esc(key)}">
          <span class="cat-tile-icon" aria-hidden="true">${meta.icon}</span>
          <span>
            <span class="cat-tile-name">${esc(meta.label)}</span>
            <span class="cat-tile-count">${count} ${count === 1 ? "event" : "events"}</span>
          </span>
        </button>
      `;
    })
    .join("");

  const filtered =
    state.category === "all"
      ? scoped
      : scoped.filter((ev) => (ev.categories || []).includes(state.category));

  els.btnResetCat.classList.toggle("hidden", state.category === "all" && state.source === "all");

  const label = (CATEGORY_META[state.category] && CATEGORY_META[state.category].label) || state.category;
  els.catResultsHeading.textContent = state.category === "all" ? "All Upcoming Events" : `${label}`;
  els.catResultsCount.textContent = `${filtered.length} upcoming`;

  if (!filtered.length) {
    els.categoryFeed.innerHTML = `
      <div class="empty-state">
        <p><strong>No upcoming events in this category with the current filters.</strong></p>
        <p>Try switching On-Base / Off-Base to "All" or resetting the source filter.</p>
      </div>
    `;
    els.loadMoreWrap.classList.add("hidden");
    return;
  }

  const visible = filtered.slice(0, state.categoryLimit);
  const groups = new Map();
  for (const ev of visible) {
    if (!groups.has(ev.date)) groups.set(ev.date, []);
    groups.get(ev.date).push(ev);
  }

  const html = [];
  for (const [ymd, dayEvs] of groups.entries()) {
    html.push(`
      <div class="day-group">
        <div class="day-heading">
          <h4>${esc(formatDayHeading(ymd, todayStr))}</h4>
          <span>${dayEvs.length} ${dayEvs.length === 1 ? "event" : "events"}</span>
        </div>
        <div class="compact-grid">${dayEvs.map(renderCompactCard).join("")}</div>
      </div>
    `);
  }
  els.categoryFeed.innerHTML = html.join("");

  const remaining = filtered.length - visible.length;
  if (remaining > 0) {
    els.loadMoreWrap.classList.remove("hidden");
    els.btnLoadMore.textContent = `Show More Events (${remaining} more)`;
  } else {
    els.loadMoreWrap.classList.add("hidden");
  }
}

function renderHolidayBanner() {
  const hh = state.data && state.data.facilities && state.data.facilities.holiday_hours;
  const safeHolidayUrl = hh ? safeUrl(hh.url, { requireHttps: true }) : "";
  if (!els.fssHolidayBanner || !hh || !safeHolidayUrl || state.scope === "off-base") {
    if (els.fssHolidayBanner) els.fssHolidayBanner.classList.add("hidden");
    return;
  }
  els.fssHolidayBanner.classList.remove("hidden");
  const clockSvg = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`;
  const label = "Minot AFB Facility Holiday Hours";
  if (hh.is_image) {
    els.fssHolidayBanner.innerHTML = `<button type="button" class="holiday-pill-btn" id="btn-open-holiday">${clockSvg}<span>${label}</span></button>`;
    const btn = document.getElementById("btn-open-holiday");
    if (btn) {
      btn.addEventListener("click", () => {
        els.holidayModalTitle.textContent = label;
        els.holidayModalBody.innerHTML = `<img src="${esc(safeHolidayUrl)}" alt="${label}" referrerpolicy="no-referrer" />`;
        els.holidayModalLink.href = safeHolidayUrl;
        els.holidayModal.showModal();
      });
    }
  } else {
    els.fssHolidayBanner.innerHTML = `<a class="holiday-pill-btn" href="${esc(safeHolidayUrl)}" target="_blank" rel="noopener noreferrer">${clockSvg}<span>${label} (PDF) &nearr;</span></a>`;
  }
}

function renderAll() {
  if (!state.data) return;
  renderSearchOverlay();
  renderHolidayBanner();
  renderSpotlightSection();
  renderCalendarSection();
  renderCategoriesSection();
}

/* ---------- Modals ---------- */

function openEventModal(eventId) {
  const ev = state.events.find((e) => e.id === eventId);
  if (!ev) return;

  const safeModalImg = safeUrl(ev.image, { requireHttps: true });
  if (safeModalImg) {
    els.modalBanner.classList.remove("hidden");
    els.modalBanner.innerHTML = `<img src="${esc(safeModalImg)}" alt="" referrerpolicy="no-referrer" data-modal-img="1" />`;
  } else {
    els.modalBanner.classList.add("hidden");
    els.modalBanner.innerHTML = "";
  }

  els.modalBadges.innerHTML = renderBadgesHtml(ev, true);
  els.modalTitle.textContent = ev.title;

  const venueParts = [ev.venue, ev.address].filter(Boolean).join(", ");
  const mapsQuery = encodeURIComponent(venueParts || (ev.scope === "on-base" ? "Minot AFB, ND" : "Minot, ND"));

  els.modalMeta.innerHTML = `
    ${
      ev.scope === "on-base"
        ? `<div class="modal-access-notice">${BASE_ACCESS_ICON}<span>Located on Minot AFB. Valid DoD ID required for base access.</span></div>`
        : ""
    }
    <div class="modal-meta-row">
      <span class="modal-meta-label">When</span>
      <span>${esc(formatFullDateTime(ev))}</span>
    </div>
    <div class="modal-meta-row">
      <span class="modal-meta-label">Where</span>
      <span>
        ${esc(venueParts || (ev.scope === "on-base" ? "Minot AFB, ND" : "Minot, ND"))}
        &nbsp;<a class="btn-link" href="https://www.google.com/maps/search/?api=1&query=${mapsQuery}" target="_blank" rel="noopener noreferrer">Map &nearr;</a>
      </span>
    </div>
    <div class="modal-meta-row">
      <span class="modal-meta-label">Source</span>
      <span>${esc(ev.source_name)}${ev.cost ? ` · ${esc(ev.cost)}` : ""}</span>
    </div>
  `;

  els.modalDesc.textContent =
    ev.description || "See the official event listing for full schedule details, registration, or entry fees.";
  const safeEventHref = safeUrl(ev.url) || "#";
  els.modalSourceLink.href = safeEventHref;
  els.modalSourceLink.classList.toggle("hidden", safeEventHref === "#");
  els.modalGcalLink.href = buildGoogleCalendarUrl(ev);
  els.modalIcsBtn.onclick = () => downloadSingleIcs(ev);

  // One-tap Share / Text a Buddy (deep link to #event=<id>)
  els.modalShareBtn.onclick = async () => {
    const shareUrl = `${window.location.origin}${window.location.pathname}#event=${encodeURIComponent(ev.id)}`;
    const where = ev.venue || (ev.scope === "on-base" ? "Minot AFB" : "Minot, ND");
    const shareText = `${ev.title} (${formatFullDateTime(ev)} @ ${where})`;
    const labelSpan = els.modalShareBtn.querySelector("span");

    if (navigator.share) {
      try {
        await navigator.share({ title: ev.title, text: shareText, url: shareUrl });
        return;
      } catch {
        // User cancelled share sheet or browser declined
      }
    }
    try {
      await navigator.clipboard.writeText(`${shareText}\n${shareUrl}`);
      if (labelSpan) {
        labelSpan.textContent = "Copied!";
        setTimeout(() => (labelSpan.textContent = "Share"), 1700);
      }
    } catch {
      window.prompt("Copy & text this event link:", shareUrl);
    }
  };

  // Update URL hash so link is directly shareable
  if (window.location.hash !== `#event=${ev.id}`) {
    history.replaceState(null, "", `#event=${ev.id}`);
  }

  els.eventModal.showModal();
}

function closeEventModal() {
  els.eventModal.close();
  if (window.location.hash.startsWith("#event=")) {
    history.replaceState(null, "", window.location.pathname + window.location.search);
  }
}

function checkDeepLinkEvent() {
  const m = window.location.hash.match(/^#event=([a-zA-Z0-9_-]+)$/);
  if (m && state.events.length) {
    openEventModal(m[1]);
  }
}

function populateSourcesModal() {
  const sources = (state.data && state.data.sources) || [];
  els.sourcesMeta.textContent = `${formatSyncTimestamp(state.data.generated_at)}.`;

  const hasErrors = sources.some((s) => s.status === "error");
  const hasCached = sources.some((s) => s.status === "cached");
  els.statusDot.className = "status-dot " + (hasErrors ? "status-err" : hasCached ? "status-warn" : "status-ok");

  els.sourcesList.innerHTML = sources
    .map((s) => {
      const dotClass = s.status === "ok" ? "status-ok" : s.status === "cached" ? "status-warn" : "status-err";
      const statusText =
        s.status === "ok"
          ? `${s.active_count} active`
          : s.status === "cached"
          ? `${s.active_count} cached (temporary retry)`
          : `Error: ${s.error || "unreachable"}`;
      return `
        <div class="source-row">
          <div class="source-left">
            <span class="status-dot ${dotClass}" aria-hidden="true"></span>
            <div>
              <strong>${esc(s.name)}</strong>
              <div class="source-sub">${esc(statusText)} · ${s.duration_sec}s</div>
            </div>
          </div>
          <a class="btn btn-ghost btn-sm" href="${esc(safeUrl(s.url) || "#")}" target="_blank" rel="noopener noreferrer">Visit &nearr;</a>
        </div>
      `;
    })
    .join("");
}

/* ---------- Interactions ---------- */

function setScope(scope) {
  state.scope = scope;
  state.categoryLimit = 24;
  els.scopeFilter.querySelectorAll(".seg-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.scope === scope);
  });
  renderAll();
}

function bindEvents() {
  els.scopeFilter.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-scope]");
    if (btn) setScope(btn.dataset.scope);
  });

  els.searchInput.addEventListener("input", () => {
    state.query = els.searchInput.value;
    renderSearchOverlay();
  });

  const clearSearch = () => {
    state.query = "";
    els.searchInput.value = "";
    renderSearchOverlay();
  };
  els.btnClearSearch.addEventListener("click", clearSearch);
  els.btnExitSearch.addEventListener("click", clearSearch);

  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== els.searchInput && !document.querySelector("dialog[open]")) {
      e.preventDefault();
      els.searchInput.focus();
    }
  });

  // Hero stat quick-jumps
  els.heroStats.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-jump]");
    if (!btn) return;
    const j = btn.dataset.jump;
    if (j === "today" || j === "weekend") {
      setSpotlightTab(j);
      document.getElementById("today-section").scrollIntoView({ behavior: "smooth" });
    } else if (j === "on-base") {
      setScope("on-base");
      document.getElementById("today-section").scrollIntoView({ behavior: "smooth" });
    } else if (j === "shooting") {
      setScope("all");
      state.category = "Shooting Sports";
      state.categoryLimit = 24;
      renderCategoriesSection();
      document.getElementById("categories-section").scrollIntoView({ behavior: "smooth" });
    } else if (j === "free") {
      setScope("all");
      state.category = "Free";
      state.categoryLimit = 24;
      renderCategoriesSection();
      document.getElementById("categories-section").scrollIntoView({ behavior: "smooth" });
    }
  });

  // Section 1: Spotlight timeframe tabs
  els.spotlightTabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-spot]");
    if (btn) setSpotlightTab(btn.dataset.spot);
  });

  // Section 2: Calendar controls
  els.calPrev.addEventListener("click", () => {
    let { year, month } = state.calMonth;
    month -= 1;
    if (month < 0) { month = 11; year -= 1; }
    state.calMonth = { year, month };
    renderCalendarSection();
  });

  els.calNext.addEventListener("click", () => {
    let { year, month } = state.calMonth;
    month += 1;
    if (month > 11) { month = 0; year += 1; }
    state.calMonth = { year, month };
    renderCalendarSection();
  });

  els.calTodayBtn.addEventListener("click", () => {
    const todayStr = getMinotTodayStr();
    const [y, m] = todayStr.split("-").map(Number);
    state.calMonth = { year: y, month: m - 1 };
    state.selectedDate = todayStr;
    renderCalendarSection();
  });

  els.calGrid.addEventListener("click", (e) => {
    const cell = e.target.closest("[data-cal-date]");
    if (!cell) return;
    state.selectedDate = cell.dataset.calDate;
    renderCalendarSection();
  });

  // Section 3: Categories & Source
  els.categoryGrid.addEventListener("click", (e) => {
    const tile = e.target.closest("[data-cat]");
    if (!tile) return;
    state.category = tile.dataset.cat;
    state.categoryLimit = 24;
    renderCategoriesSection();
  });

  els.sourceSelect.addEventListener("change", () => {
    state.source = els.sourceSelect.value;
    state.categoryLimit = 24;
    renderCategoriesSection();
  });

  els.btnResetCat.addEventListener("click", () => {
    state.category = "all";
    state.source = "all";
    els.sourceSelect.value = "all";
    state.categoryLimit = 24;
    renderCategoriesSection();
  });

  els.btnLoadMore.addEventListener("click", () => {
    state.categoryLimit += 30;
    renderCategoriesSection();
  });

  // CSP-safe delegated broken-image fallback (no inline onerror handlers)
  document.addEventListener(
    "error",
    (e) => {
      const img = e.target;
      if (!(img instanceof HTMLImageElement)) return;
      if (img.dataset.cardImg) {
        const parent = img.parentElement;
        if (parent) {
          parent.className = `card-media-fallback ${parent.dataset.fallbackCls || "theme-community"}`;
        }
        img.remove();
      } else if (img.dataset.modalImg) {
        if (img.parentElement) img.parentElement.classList.add("hidden");
        img.remove();
      }
    },
    true
  );

  // Delegated card open across all sections
  const handleCardOpen = (e) => {
    const card = e.target.closest("[data-event-id]");
    if (card) openEventModal(card.dataset.eventId);
  };
  const handleCardKey = (e) => {
    if (e.key === "Enter" || e.key === " ") {
      const card = e.target.closest("[data-event-id]");
      if (card) {
        e.preventDefault();
        openEventModal(card.dataset.eventId);
      }
    }
  };
  document.querySelector("main").addEventListener("click", handleCardOpen);
  document.querySelector("main").addEventListener("keydown", handleCardKey);

  // Modals
  els.modalClose.addEventListener("click", closeEventModal);
  els.eventModal.addEventListener("cancel", (e) => {
    e.preventDefault();
    closeEventModal();
  });
  document.querySelectorAll(".modal-dismiss").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest("dialog").close());
  });
  [els.eventModal, els.holidayModal, els.appModal, els.subscribeModal, els.sourcesModal].forEach((dlg) => {
    dlg.addEventListener("click", (e) => {
      if (e.target === dlg) {
        if (dlg === els.eventModal) closeEventModal();
        else dlg.close();
      }
    });
  });

  // Save as Phone App modal + Mobile-only floating bottom banner (auto-hides once installed)
  const isStandaloneApp =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  let deferredInstallPrompt = null;

  const hideMobileInstallBar = (rememberDays = 0) => {
    if (els.mobileInstallBar) els.mobileInstallBar.classList.add("hidden");
    document.body.classList.remove("has-install-bar");
    if (rememberDays > 0) {
      const until = Date.now() + rememberDays * 24 * 60 * 60 * 1000;
      localStorage.setItem("minot-install-dismiss-until", String(until));
    }
  };

  if (isStandaloneApp) {
    // Already opened from Home Screen icon: hide install prompts cleanly
    if (els.btnAppGuide) els.btnAppGuide.classList.add("hidden");
    hideMobileInstallBar(0);
  } else {
    const dismissUntil = Number(localStorage.getItem("minot-install-dismiss-until") || "0");
    if (Date.now() > dismissUntil && els.mobileInstallBar) {
      setTimeout(() => {
        els.mobileInstallBar.classList.remove("hidden");
        document.body.classList.add("has-install-bar");
      }, 650);
    }
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    els.nativeInstallWrap.classList.remove("hidden");
  });

  window.addEventListener("appinstalled", () => {
    deferredInstallPrompt = null;
    if (els.btnAppGuide) els.btnAppGuide.classList.add("hidden");
    hideMobileInstallBar(0);
  });

  const triggerInstallOrGuide = async () => {
    if (deferredInstallPrompt) {
      deferredInstallPrompt.prompt();
      const choice = await deferredInstallPrompt.userChoice;
      deferredInstallPrompt = null;
      els.nativeInstallWrap.classList.add("hidden");
      if (choice && choice.outcome === "accepted") {
        hideMobileInstallBar(0);
        return;
      }
    }
    const isAndroid = /android/i.test(navigator.userAgent);
    setAppGuideOs(isAndroid ? "android" : "ios");
    els.appModal.showModal();
  };

  els.btnNativeInstall.addEventListener("click", triggerInstallOrGuide);
  if (els.btnBarInstall) els.btnBarInstall.addEventListener("click", triggerInstallOrGuide);
  if (els.btnBarDismiss) els.btnBarDismiss.addEventListener("click", () => hideMobileInstallBar(14));

  const setAppGuideOs = (os) => {
    els.appOsTabs.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.os === os));
    els.stepsIos.classList.toggle("hidden", os !== "ios");
    els.stepsAndroid.classList.toggle("hidden", os !== "android");
  };

  els.appOsTabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-os]");
    if (btn) setAppGuideOs(btn.dataset.os);
  });

  els.btnAppGuide.addEventListener("click", () => {
    const isAndroid = /android/i.test(navigator.userAgent);
    setAppGuideOs(isAndroid ? "android" : "ios");
    els.appModal.showModal();
  });

  window.addEventListener("hashchange", checkDeepLinkEvent);

  els.btnSubscribe.addEventListener("click", () => els.subscribeModal.showModal());
  els.btnSources.addEventListener("click", () => els.sourcesModal.showModal());

  document.querySelectorAll(".copy-feed-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const fullUrl = new URL(btn.dataset.feed, window.location.href).href;
      try {
        await navigator.clipboard.writeText(fullUrl);
        const orig = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(() => (btn.textContent = orig), 1600);
      } catch {
        window.prompt("Copy this calendar URL:", fullUrl);
      }
    });
  });
}

async function init() {
  initTheme();
  initMinotWeather();
  bindEvents();

  const todayStr = getMinotTodayStr();
  const [y, m] = todayStr.split("-").map(Number);
  state.calMonth = { year: y, month: m - 1 };
  state.selectedDate = todayStr;

  try {
    const resp = await fetch("data/events.json", { cache: "no-cache" });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    state.data = data;
    state.events = data.events || [];

    const activeSources = (data.sources || []).filter((s) => s.active_count > 0);
    els.sourceSelect.innerHTML =
      `<option value="all">All Sources (${activeSources.length})</option>` +
      activeSources.map((s) => `<option value="${esc(s.id)}">${esc(s.name)} (${s.active_count})</option>`).join("");

    if (els.syncStamp) els.syncStamp.textContent = formatSyncTimestamp(data.generated_at);

    // Populate live auto-synced facility hours (Rough Rider Lanes, Rough Rider Golf Course & Holiday Hours)
    const fac = data.facilities || {};
    const bowlingEl = document.getElementById("fac-bowling-hours");
    if (bowlingEl && fac.bowling && fac.bowling.hours_summary) {
      bowlingEl.textContent = `Current hours: ${fac.bowling.hours_summary}. Multi-sport simulator, leagues & major sports on TV. Call ${fac.bowling.phone || "701-727-4715"}.`;
    }
    const golfEl = document.getElementById("fac-golf-hours");
    if (golfEl && fac.golf && fac.golf.hours_summary) {
      golfEl.textContent = `${fac.golf.hours_summary}. Open to military (E1-E4 discounts) and the general public off US-83. Call ${fac.golf.phone || "701-723-3164"}.`;
    }

    renderHeroStats();
    populateSourcesModal();
    renderAll();
    checkDeepLinkEvent();
  } catch (err) {
    els.spotlightFeed.innerHTML = `
      <div class="empty-state">
        <p><strong>Couldn't load event data yet.</strong></p>
        <p>Run <code>python3 scraper/sync.py</code> to pull fresh Minot events, then reload.</p>
        <p class="err-detail">${esc(err.message)}</p>
      </div>
    `;
  }
}

init();
