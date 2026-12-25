(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const nf = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 0 });
  const nf2 = new Intl.NumberFormat("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  const app = {
    data: null,
    symbol: "HPG",
    side: "BUY",
    range: 60,
    busy: false,
  };
  let chartGeom = null;

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (char) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[char]));
  }

  function money(value) {
    return `${nf.format(Math.round(Number(value) || 0))} ₫`;
  }

  function signedMoney(value) {
    const num = Math.round(Number(value) || 0);
    if (num > 0) return `+${nf.format(num)} ₫`;
    if (num < 0) return `−${nf.format(Math.abs(num))} ₫`;
    return "0 ₫";
  }

  function signedInt(value) {
    const num = Math.round(Number(value) || 0);
    if (num > 0) return `+${nf.format(num)}`;
    if (num < 0) return `−${nf.format(Math.abs(num))}`;
    return "0";
  }

  function pct(value, withSign = true) {
    const num = Number(value) || 0;
    const body = nf2.format(Math.abs(num));
    if (num > 0) return `${withSign ? "+" : ""}${body}%`;
    if (num < 0) return `−${body}%`;
    return `${body}%`;
  }

  function compact(value) {
    const num = Number(value) || 0;
    const abs = Math.abs(num);
    if (abs >= 1_000_000_000) return `${(num / 1_000_000_000).toFixed(2).replace(".", ",")} tỷ`;
    if (abs >= 1_000_000) return `${(num / 1_000_000).toFixed(2).replace(".", ",")} tr`;
    return nf.format(Math.round(num));
  }

  function directionText(value) {
    if (value > 0) return "positive";
    if (value < 0) return "negative-text";
    return "muted";
  }

  function toast(title, message = "", kind = "info") {
    const stack = $("toastStack");
    const node = document.createElement("div");
    node.className = `toast ${kind}`;
    node.innerHTML = `<div><strong>${escapeHtml(title)}</strong>${message ? `<p>${escapeHtml(message)}</p>` : ""}</div>`;
    stack.appendChild(node);
    setTimeout(() => {
      node.style.opacity = "0";
      node.style.transform = "translateY(4px)";
      node.style.transition = "opacity .25s ease, transform .25s ease";
      setTimeout(() => node.remove(), 260);
    }, 4200);
  }

  async function api(path, options = {}) {
    const response = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    let payload = null;
    try {
      payload = await response.json();
    } catch (_) {
      payload = null;
    }
    if (!response.ok) {
      const reason = payload && (payload.reason || payload.detail);
      throw new Error(reason || `Lỗi máy chủ (${response.status})`);
    }
    return payload;
  }

  async function getState(symbol) {
    return api(`/api/state?symbol=${encodeURIComponent(symbol || "HPG")}`);
  }

  async function loadState(symbol = app.symbol) {
    try {
      const data = await getState(symbol);
      setData(data);
    } catch (error) {
      toast("Không tải được dữ liệu", error.message, "error");
    }
  }

  function setData(data) {
    if (!data) return;
    app.data = data;
    app.symbol = data.selected || app.symbol;
    render();
  }

  function isDead() {
    return Boolean(app.data && app.data.tokens && app.data.tokens.status === "dead");
  }

  function setBusy(value) {
    app.busy = value;
    $("advanceBtn").disabled = value || isDead();
    $("resetBtn").disabled = value;
    $("botToggle").disabled = value;
    const submit = $("submitBtn");
    if (submit) submit.disabled = value || isDead() || getQty() < 100;
  }

  function render() {
    if (!app.data) return;
    renderTop();
    renderNav();
    renderToken();
    renderSymbolOptions();
    renderWatchlist();
    renderChart();
    renderTicket();
    renderPositions();
    renderOrders();
    renderJournal();
    renderMetrics();
    renderBot();
    renderDeath();
    setBusy(app.busy);
  }

  function renderTop() {
    const { account, progress } = app.data;
    $("sessionText").textContent = `Phiên ${progress.current}/${progress.total}`;
    $("sessionNext").textContent = progress.next_date
      ? `Kế tiếp ${progress.next_date}`
      : "Đã hết dữ liệu mô phỏng";
  }

  function renderNav() {
    const account = app.data.account;
    const metrics = app.data.metrics;
    const pnl = Number(account.total_pnl) || 0;
    const pnlPct = Number(account.total_pnl_pct) || 0;

    $("navValue").innerHTML = `${nf.format(account.nav)} <small>₫</small>`;
    $("pnlPill").textContent = pct(pnlPct);
    $("pnlPill").className = `pill ${pnl > 0 ? "" : pnl < 0 ? "negative" : "neutral"}`;
    $("asOfText").textContent = `Cập nhật ${account.as_of} · phiên ${app.data.progress.current}/${app.data.progress.total}`;
    $("pnlValue").textContent = signedMoney(pnl);
    $("pnlValue").className = directionText(pnl);
    $("scoreValueMini").textContent = Math.round(Number(metrics.score) || 0);
    $("cashAvailable").textContent = money(account.cash_available);
    $("cashPending").textContent = money(account.cash_pending);
    $("positionsValue").textContent = money(account.positions_value);

    renderEquity();
  }

  function renderEquity() {
    const equity = app.data.equity || [];
    const values = equity.map((point) => Number(point.nav) || 0);
    if (!values.length) {
      $("equityChart").innerHTML = "";
      return;
    }
    const series = values.length === 1 ? [values[0], values[0]] : values;
    const width = 600;
    const height = 104;
    const pad = 6;
    const min = Math.min(...series);
    const max = Math.max(...series);
    const span = max - min || 1;
    const flat = max === min;
    const yOf = (value) => (flat ? height / 2 : pad + (1 - (value - min) / span) * (height - pad * 2));
    const path = series.map((value, index) => {
      const x = (index / (series.length - 1)) * width;
      return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${yOf(value).toFixed(1)}`;
    }).join(" ");    const area = flat ? "" : `${path} L${width},${height} L0,${height} Z`;
    const up = series[series.length - 1] >= series[0];
    const stroke = up ? "#16d39a" : "#ff5c6c";
    $("equityChart").innerHTML = `
      <svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">
        <defs>
          <linearGradient id="eqFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="${stroke}" stop-opacity="0.2"/>
            <stop offset="100%" stop-color="${stroke}" stop-opacity="0"/>
          </linearGradient>
        </defs>
        <line x1="0" y1="${height - pad}" x2="${width}" y2="${height - pad}" stroke="#1b2636" stroke-dasharray="3 4"/>
        ${area ? `<path d="${area}" fill="url(#eqFill)"></path>` : ""}
        <path d="${path}" fill="none" stroke="${stroke}" stroke-width="1.7" vector-effect="non-scaling-stroke"${flat ? ' stroke-dasharray="4 4" opacity="0.75"' : ""}></path>
      </svg>`;
  }

  function renderToken() {
    const token = app.data.tokens;
    const card = $("tokenCard");
    card.classList.remove("alive", "wounded", "dead");
    card.classList.add(token.status || "alive");

    const labels = { alive: "SỐNG", wounded: "BỊ THƯƠNG", dead: "CHẾT TOKEN" };
    $("tokenStatus").textContent = labels[token.status] || "SỐNG";
    $("tokenStatus").className = `status-chip ${token.status || "alive"}`;
    $("tokenBalance").textContent = nf.format(token.balance);
    $("tokenRule").textContent = token.rule || "";
    $("tokenMeter").style.width = `${Math.min(100, Math.max(2, token.balance / 10))}%`;
    $("tokenBreakdown").innerHTML = `
      <span>Thưởng <b class="${token.earned >= 0 ? "gain" : "loss"}">${signedInt(token.earned)}</b></span>
      <span>Drawdown <b class="${token.drawdown_penalty ? "loss" : ""}">${signedInt(-token.drawdown_penalty)}</b></span>
      <span>Phí <b class="${token.cost_penalty ? "loss" : ""}">${signedInt(-token.cost_penalty)}</b></span>`;
  }

  function renderSymbolOptions() {
    const select = $("symbolSelect");
    const rows = app.data.watchlist || [];
    const signature = rows.map((row) => row.symbol).join(",");
    if (select.dataset.signature !== signature) {
      select.innerHTML = rows.map((row) => `<option value="${escapeHtml(row.symbol)}">${escapeHtml(row.symbol)} · ${escapeHtml(row.name)}</option>`).join("");
      select.dataset.signature = signature;
    }
    select.value = app.symbol;
  }

  function sparkline(values, up) {
    const points = (values && values.length ? values : [0, 0]).map((value) => Number(value) || 0);
    const width = 64;
    const height = 24;
    const min = Math.min(...points);
    const max = Math.max(...points);
    const span = max - min || 1;
    const path = points.map((value, index) => {
      const x = points.length === 1 ? width / 2 : (index / (points.length - 1)) * width;
      const y = 3 + (1 - (value - min) / span) * (height - 6);
      return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
    const color = up ? "#16d39a" : "#ff5c6c";
    return `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true"><path d="${path}" fill="none" stroke="${color}" stroke-width="1.5" vector-effect="non-scaling-stroke" opacity="0.95"></path></svg>`;
  }

  function renderWatchlist() {
    const rows = app.data.watchlist || [];
    $("watchCount").textContent = `${rows.length} mã`;
    $("watchlist").innerHTML = rows.map((row) => `
      <button type="button" class="watch-row ${row.symbol === app.symbol ? "selected" : ""}" data-symbol="${escapeHtml(row.symbol)}" title="${escapeHtml(row.name)} · ${escapeHtml(row.sector)}">
        <span class="watch-symbol">
          <strong>${escapeHtml(row.symbol)}</strong>
          <span>${escapeHtml(row.name)}</span>
        </span>
        <span class="spark">${sparkline(row.spark, row.change >= 0)}</span>
        <span class="watch-quote">
          <strong>${nf.format(Math.round(row.last))}</strong>
          <span class="${directionText(row.change)}">${pct(row.change_pct)}</span>
        </span>
      </button>`).join("");
  }

  function sma(values, period) {
    const output = [];
    let sum = 0;
    for (let index = 0; index < values.length; index += 1) {
      sum += values[index];
      if (index >= period) sum -= values[index - period];
      output.push(index >= period - 1 ? sum / period : null);
    }
    return output;
  }

  function priceSvg(series, count) {
    const visible = series.slice(-count);
    const box = $("chartBox");
    const width = Math.max(320, Math.round(box.clientWidth || 920));
    const height = Math.max(260, Math.round(box.clientHeight || 380));
    const pad = { left: 54, right: 18, top: 16, bottom: 24 };
    const volumeHeight = 60;
    const gap = 16;
    const plotWidth = width - pad.left - pad.right;
    const priceBottom = height - pad.bottom - volumeHeight - gap;
    const priceHeight = priceBottom - pad.top;
    const slot = plotWidth / Math.max(visible.length, 1);

    const lows = visible.map((bar) => Number(bar.low));
    const highs = visible.map((bar) => Number(bar.high));
    let min = Math.min(...lows);
    let max = Math.max(...highs);
    const padRange = (max - min) * 0.09 || max * 0.01 || 1;
    min -= padRange;
    max += padRange;

    const yPrice = (value) => pad.top + (1 - (value - min) / (max - min || 1)) * priceHeight;
    const closeValues = series.map((bar) => Number(bar.close));
    const sma5 = sma(closeValues, 5);
    const sma20 = sma(closeValues, 20);
    const offset = series.length - visible.length;

    const pathFor = (values) => {
      const points = [];
      for (let index = 0; index < visible.length; index += 1) {
        const value = values[offset + index];
        if (value == null || Number.isNaN(value)) continue;
        const x = pad.left + slot * (index + 0.5);
        points.push(`${points.length ? "L" : "M"}${x.toFixed(1)},${yPrice(value).toFixed(1)}`);
      }
      return points.join(" ");
    };

    const maxVolume = Math.max(...visible.map((bar) => Number(bar.volume) || 0), 1);
    const grid = [0, 1, 2, 3, 4].map((step) => {
      const y = pad.top + (priceHeight / 4) * step;
      const value = max - (max - min) * (step / 4);
      return `<line x1="${pad.left}" y1="${y.toFixed(1)}" x2="${width - pad.right}" y2="${y.toFixed(1)}" stroke="#1b2636" stroke-width="1"/>
        <text x="${pad.left - 8}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#536173" font-size="10" font-family="monospace">${nf.format(Math.round(value))}</text>`;
    }).join("");

    const candleWidth = Math.max(2.2, Math.min(13, slot * 0.62));
    const candles = visible.map((bar, index) => {
      const x = pad.left + slot * (index + 0.5);
      const open = Number(bar.open);
      const close = Number(bar.close);
      const high = Number(bar.high);
      const low = Number(bar.low);
      const up = close >= open;
      const color = up ? "#16d39a" : "#ff5c6c";
      const bodyTop = Math.min(yPrice(open), yPrice(close));
      const bodyBottom = Math.max(yPrice(open), yPrice(close));
      const bodyHeight = Math.max(1, bodyBottom - bodyTop);
      return `<line x1="${x.toFixed(1)}" y1="${yPrice(high).toFixed(1)}" x2="${x.toFixed(1)}" y2="${yPrice(low).toFixed(1)}" stroke="${color}" stroke-width="1" opacity="0.9"/>
        <rect x="${(x - candleWidth / 2).toFixed(1)}" y="${bodyTop.toFixed(1)}" width="${candleWidth.toFixed(1)}" height="${bodyHeight.toFixed(1)}" rx="1" fill="${color}" opacity="${up ? 0.95 : 0.9}"/>`;
    }).join("");

    const volumes = visible.map((bar, index) => {
      const x = pad.left + slot * (index + 0.5);
      const barHeight = Math.max(1, (Number(bar.volume) / maxVolume) * volumeHeight);
      const y = height - pad.bottom - barHeight;
      const up = Number(bar.close) >= Number(bar.open);
      return `<rect x="${(x - candleWidth / 2).toFixed(1)}" y="${y.toFixed(1)}" width="${candleWidth.toFixed(1)}" height="${barHeight.toFixed(1)}" fill="${up ? "#16d39a" : "#ff5c6c"}" opacity="0.24"/>`;
    }).join("");

    const xLabelIndexes = [...new Set([0, Math.floor((visible.length - 1) / 3), Math.floor(((visible.length - 1) * 2) / 3), visible.length - 1])];
    const xLabels = xLabelIndexes.map((index) => {
      const bar = visible[index];
      if (!bar) return "";
      const x = pad.left + slot * (index + 0.5);
      const date = String(bar.date || "");
      return `<text x="${x.toFixed(1)}" y="${height - 7}" text-anchor="middle" fill="#536173" font-size="9.5" font-family="monospace">${escapeHtml(date.slice(8, 10))}/${escapeHtml(date.slice(5, 7))}</text>`;
    }).join("");

    chartGeom = { visible, width, height, pad, slot, priceHeight, min, max, yPrice, priceBottom, count: visible.length };

    return `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
      <rect x="0" y="0" width="${width}" height="${height}" fill="transparent"></rect>
      ${grid}
      <line x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}" stroke="#1b2636" stroke-width="1"/>
      ${volumes}
      ${candles}
      <path d="${pathFor(sma5)}" fill="none" stroke="#5b8cff" stroke-width="1.5" opacity="0.9"></path>
      <path d="${pathFor(sma20)}" fill="none" stroke="#f5b84b" stroke-width="1.5" opacity="0.9"></path>
      ${xLabels}
    </svg>`;
  }

  function renderChart() {
    const series = app.data.series[app.symbol] || [];
    const visible = series.slice(-app.range);
    const last = visible[visible.length - 1];
    const previous = visible.length > 1 ? visible[visible.length - 2] : last;
    const meta = app.data.selected_meta || { name: app.symbol, sector: "" };

    $("symbolAvatar").textContent = app.symbol;
    $("symbolName").textContent = meta.name || app.symbol;
    $("symbolSector").textContent = meta.sector || "—";
    $("chartRangeLabel").textContent = `${visible.length} phiên gần nhất`;

    if (!last) {
      $("priceChart").innerHTML = '<div class="loading">Không có dữ liệu cho mã này.</div>';
      $("symbolPrice").textContent = "—";
      $("symbolChange").textContent = "—";
      return;
    }
    const change = Number(last.close) - Number(previous.close);
    const changePct = previous.close ? (change / Number(previous.close)) * 100 : 0;
    $("symbolPrice").textContent = money(last.close);
    $("symbolChange").textContent = pct(changePct);
    $("symbolChange").className = directionText(change);
    $("priceChart").innerHTML = priceSvg(series, app.range);
  }

  function tickSize(price) {
    if (price >= 50_000) return 100;
    if (price >= 10_000) return 50;
    return 10;
  }

  function roundTick(price, up) {
    const tick = tickSize(price);
    const raw = price / tick;
    return (up ? Math.ceil(raw - 1e-9) : Math.floor(raw + 1e-9)) * tick;
  }

  function getQty() {
    const raw = Math.floor(Number($("qtyInput").value) || 0);
    return Math.max(0, Math.floor(raw / 100) * 100);
  }

  function calcMaxQty() {
    if (!app.data) return 0;
    const series = app.data.series[app.symbol] || [];
    const last = series[series.length - 1];
    if (!last) return 0;
    if (app.side === "BUY") {
      const price = Number(last.close) * 1.001 * 1.0015;
      return Math.max(0, Math.floor(Number(app.data.account.cash_available) / price / 100) * 100);
    }
    const position = app.data.selected_position;
    return Math.max(0, Math.floor(Number(position ? position.available_qty : 0) / 100) * 100);
  }

  function renderTicket() {
    const data = app.data;
    const code = app.symbol;
    const series = data.series[code] || [];
    const last = series[series.length - 1];
    if (!last) return;
    const ref = Number(last.close);
    const side = app.side;
    const qty = getQty();
    const position = data.selected_position;

    $("ticketSymbol").textContent = code;
    $("symbolSelect").value = code;
    $("refPrice").textContent = money(ref);
    document.querySelectorAll("#sideToggle .side-btn").forEach((button) => {
      button.classList.toggle("active", button.dataset.side === side);
    });

    const estPrice = roundTick(ref * (side === "BUY" ? 1.001 : 0.999), side === "BUY");
    const notional = estPrice * qty;
    const fee = Math.round(notional * 0.0015);
    const tax = side === "SELL" ? Math.round(notional * 0.001) : 0;
    const total = side === "BUY" ? notional + fee : notional - fee - tax;

    $("estPrice").textContent = money(estPrice);
    $("estFee").textContent = money(fee);
    $("estTax").textContent = money(tax);
    $("taxRow").classList.toggle("hidden", side === "BUY");
    $("estTotal").textContent = money(total);
    $("totalLabel").textContent = side === "BUY" ? "Cần thanh toán" : "Thực nhận";
    $("powerLabel").textContent = side === "BUY" ? "Sức mua khả dụng" : "Cổ phiếu khả dụng";
    $("powerValue").textContent = side === "BUY"
      ? money(data.account.cash_available)
      : `${nf.format(position ? position.available_qty : 0)} cp`;

    const submit = $("submitBtn");
    submit.className = `btn submit ${side === "BUY" ? "buy" : "sell"}`;
    submit.textContent = app.busy ? "Đang xử lý…" : `${side === "BUY" ? "Đặt mua" : "Đặt bán"} ${qty || 0} ${code}`;
    submit.disabled = app.busy || isDead() || qty < 100;
  }

  function renderPositions() {
    const positions = app.data.positions || [];
    $("positionCount").textContent = `${positions.length} vị thế`;
    $("positionsEmpty").classList.toggle("hidden", positions.length > 0);
    $("positionsBody").innerHTML = positions.map((position) => {
      const ready = Number(position.available_qty) >= Number(position.qty);
      return `<tr>
        <td><span class="symbol-cell">${escapeHtml(position.symbol)}</span></td>
        <td class="num">${nf.format(position.qty)}</td>
        <td class="num">${nf.format(position.available_qty)}</td>
        <td class="num">${nf.format(Math.round(position.avg_cost))}</td>
        <td class="num">${nf.format(Math.round(position.last_price))}</td>
        <td class="num">${money(position.market_value)}</td>
        <td class="num ${directionText(position.pnl)}">${signedMoney(position.pnl)} <span class="muted small">${pct(position.pnl_pct)}</span></td>
        <td>${ready ? '<span class="status filled">Sẵn sàng</span>' : '<span class="status pending">Chờ T+2</span>'}</td>
      </tr>`;
    }).join("");
    if (positions.length) $("positionsEmpty").classList.add("hidden");
  }

  function renderOrders() {
    const orders = app.data.orders || [];
    $("orderCount").textContent = `${orders.length} lệnh`;
    $("ordersEmpty").classList.toggle("hidden", orders.length > 0);
    $("ordersBody").innerHTML = orders.map((order) => {
      const status = String(order.status || "").toUpperCase();
      const cls = status === "FILLED" ? "filled" : status === "REJECTED" ? "rejected" : "pending";
      const fees = Number(order.fee) + Number(order.tax);
      return `<tr title="${escapeHtml(order.reason || "")}">
        <td class="muted">#${order.id}</td>
        <td><span class="symbol-cell">${escapeHtml(order.symbol)}</span></td>
        <td><span class="side ${order.side === "BUY" ? "buy" : "sell"}">${order.side === "BUY" ? "MUA" : "BÁN"}</span></td>
        <td class="num">${nf.format(order.qty)}</td>
        <td><span class="status ${cls}">${escapeHtml(status === "PENDING" ? "CHỜ KHỚP" : status === "FILLED" ? "ĐÃ KHỚP" : "TỪ CHỐI")}</span></td>
        <td class="num">${order.fill_price ? nf.format(Math.round(order.fill_price)) : "—"}</td>
        <td class="num">${fees ? money(fees) : "—"}</td>
      </tr>`;
    }).join("");
  }

  function renderJournal() {
    const journal = app.data.journal || [];
    $("journal").innerHTML = journal.length
      ? journal.map((entry) => `
        <div class="journal-item" data-kind="${escapeHtml(entry.kind)}">
          <div class="journal-meta"><span>${escapeHtml(entry.date)}</span><span class="journal-kind">${escapeHtml(entry.kind)}</span></div>
          <div class="journal-message">${escapeHtml(entry.message)}</div>
        </div>`).join("")
      : '<div class="empty">Chưa có hoạt động.</div>';
  }

  function renderMetrics() {
    const metrics = app.data.metrics;
    $("mReturn").textContent = pct(metrics.return_pct);
    $("mReturn").className = directionText(metrics.return_pct);
    $("mDrawdown").textContent = pct(metrics.max_drawdown_pct, false);
    $("mDrawdown").className = Number(metrics.max_drawdown_pct) < 0 ? "negative-text" : "";
    $("mWinRate").textContent = metrics.sell_count ? pct(metrics.win_rate) : "—";
    $("mProfitFactor").textContent = metrics.profit_factor == null ? "—" : Number(metrics.profit_factor).toFixed(2).replace(".", ",");
    $("mCosts").textContent = money(Number(metrics.fees_paid) + Number(metrics.tax_paid));
    $("mTurnover").textContent = pct(metrics.turnover_pct, false);
    $("gradeBadge").textContent = metrics.grade || "—";
    $("lessonsList").innerHTML = (app.data.lessons || []).map((lesson) => `<li>${escapeHtml(lesson)}</li>`).join("");
  }

  function renderBot() {
    const bot = app.data.bot;
    $("botToggle").checked = Boolean(bot.enabled);
    $("botText").textContent = bot.enabled
      ? `Đang bật · ${bot.symbol} · SMA ${bot.fast}/${bot.slow} · phân bổ ${nf.format(bot.allocation_pct)}%`
      : `Đang tắt · SMA ${bot.fast}/${bot.slow} · phân bổ ${nf.format(bot.allocation_pct)}%`;
  }

  function renderDeath() {
    const dead = isDead();
    $("deathBanner").classList.toggle("hidden", !dead);
    if (dead) {
      $("submitBtn").disabled = true;
      $("submitBtn").textContent = "Tài khoản đã chết token";
    }
  }

  function updateQuote() {
    if (!app.data) return;
    const input = $("qtyInput");
    const qty = getQty();
    if (qty !== Number(input.value)) input.value = String(qty);
    renderTicket();
  }

  function selectSymbol(symbol) {
    if (!symbol || symbol === app.symbol) return;
    app.symbol = symbol;
    loadState(symbol);
  }

  async function submitOrder() {
    if (app.busy || isDead()) return;
    const qty = getQty();
    if (qty < 100) {
      toast("Khối lượng chưa hợp lệ", "Khối lượng phải là bội số của 100 cổ phiếu.", "warn");
      return;
    }
    setBusy(true);
    renderTicket();
    try {
      const result = await api("/api/order", {
        method: "POST",
        body: JSON.stringify({ symbol: app.symbol, side: app.side, qty }),
      });
      if (result.state) setData(result.state);
      if (result.ok) {
        toast(`${app.side === "BUY" ? "Đã đặt mua" : "Đã đặt bán"} ${nf.format(qty)} ${app.symbol}`, "Lệnh sẽ khớp ở phiên kế tiếp.", "success");
      } else {
        toast("Lệnh bị từ chối", result.reason || "Không rõ lý do.", "error");
      }
    } catch (error) {
      toast("Không gửi được lệnh", error.message, "error");
    } finally {
      setBusy(false);
      render();
    }
  }

  async function advanceSession() {
    if (app.busy || isDead()) return;
    const keep = app.symbol;
    setBusy(true);
    try {
      const result = await api("/api/advance", { method: "POST" });
      if (result.state) {
        let next = result.state;
        if (keep && next.selected !== keep) {
          try { next = await getState(keep); } catch (_) { /* keep default */ }
        }
        setData(next);
      }
      if (!result.ok) {
        toast("Không thể sang phiên", result.reason || "Đã hết dữ liệu.", "warn");
      } else {
        const fills = (result.fills || []).filter((fill) => fill.status === "FILLED");
        const botOrders = (result.bot_orders || []).filter((order) => order.ok);
        const bits = [];
        if (fills.length) bits.push(`${fills.length} lệnh khớp`);
        if (botOrders.length) bits.push(`bot đặt ${botOrders.length} lệnh`);
        toast("Đã sang phiên mới", bits.join(" · ") || "Không có lệnh nào khớp.", "success");
      }
    } catch (error) {
      toast("Không thể sang phiên", error.message, "error");
    } finally {
      setBusy(false);
      render();
    }
  }

  async function resetAccount() {
    if (!confirm("Đặt lại toàn bộ tài khoản mô phỏng về 10.000.000 ₫?")) return;
    setBusy(true);
    try {
      const result = await api("/api/reset", { method: "POST" });
      if (result.state) setData(result.state);
      toast("Đã đặt lại", "Tài khoản mô phỏng về 10.000.000 ₫.", "success");
    } catch (error) {
      toast("Không thể đặt lại", error.message, "error");
    } finally {
      setBusy(false);
      render();
    }
  }

  async function toggleBot() {
    if (app.busy) return;
    const enabled = $("botToggle").checked;
    setBusy(true);
    try {
      const result = await api("/api/bot", {
        method: "POST",
        body: JSON.stringify({ enabled, symbol: app.symbol }),
      });
      if (result.state) setData(result.state);
      toast(enabled ? "Đã bật bot SMA" : "Đã tắt bot SMA", enabled ? "Bot sẽ tự đặt lệnh khi SMA 5 cắt SMA 20." : "", "info");
    } catch (error) {
      $("botToggle").checked = !enabled;
      toast("Không đổi được trạng thái bot", error.message, "error");
    } finally {
      setBusy(false);
      render();
    }
  }

  function showTooltip(event) {
    if (!chartGeom) return;
    const box = $("chartBox");
    const rect = box.getBoundingClientRect();
    const svgX = ((event.clientX - rect.left) / rect.width) * chartGeom.width;
    const index = Math.floor((svgX - chartGeom.pad.left) / chartGeom.slot);
    if (index < 0 || index >= chartGeom.visible.length) {
      $("chartTooltip").classList.add("hidden");
      return;
    }
    const bar = chartGeom.visible[index];
    const tooltip = $("chartTooltip");
    const change = Number(bar.close) - Number(bar.open);
    tooltip.innerHTML = `
      <strong>${escapeHtml(bar.date)}</strong>
      <div class="row"><span>Mở</span><b>${nf.format(Math.round(bar.open))}</b></div>
      <div class="row"><span>Cao</span><b>${nf.format(Math.round(bar.high))}</b></div>
      <div class="row"><span>Thấp</span><b>${nf.format(Math.round(bar.low))}</b></div>
      <div class="row"><span>Đóng</span><b class="${directionText(change)}">${nf.format(Math.round(bar.close))}</b></div>
      <div class="row"><span>Khối lượng</span><b>${compact(bar.volume)}</b></div>`;
    const x = ((chartGeom.pad.left + chartGeom.slot * (index + 0.5)) / chartGeom.width) * rect.width;
    const y = (chartGeom.yPrice(Number(bar.close)) / chartGeom.height) * rect.height;
    tooltip.style.left = `${Math.max(80, Math.min(rect.width - 80, x))}px`;
    tooltip.style.top = `${Math.max(56, y - 8)}px`;
    tooltip.classList.remove("hidden");
  }

  function bindEvents() {
    $("advanceBtn").addEventListener("click", advanceSession);
    $("resetBtn").addEventListener("click", resetAccount);
    $("deathResetBtn").addEventListener("click", resetAccount);
    $("submitBtn").addEventListener("click", submitOrder);
    $("botToggle").addEventListener("change", toggleBot);

    document.querySelectorAll("#sideToggle .side-btn").forEach((button) => {
      button.addEventListener("click", () => {
        app.side = button.dataset.side === "SELL" ? "SELL" : "BUY";
        renderTicket();
      });
    });

    $("qtyMinus").addEventListener("click", () => {
      $("qtyInput").value = String(Math.max(100, getQty() - 100));
      updateQuote();
    });
    $("qtyPlus").addEventListener("click", () => {
      $("qtyInput").value = String(getQty() + 100);
      updateQuote();
    });
    $("qtyInput").addEventListener("input", updateQuote);
    document.querySelectorAll(".quick-row .chip[data-qty]").forEach((button) => {
      button.addEventListener("click", () => {
        $("qtyInput").value = button.dataset.qty;
        updateQuote();
      });
    });
    $("maxQty").addEventListener("click", () => {
      const max = calcMaxQty();
      if (max >= 100) {
        $("qtyInput").value = String(max);
        updateQuote();
      } else {
        toast("Không đủ sức mua", "Số lượng khả dụng chưa đủ một lô 100 cổ phiếu.", "warn");
      }
    });

    $("watchlist").addEventListener("click", (event) => {
      const row = event.target.closest("[data-symbol]");
      if (row) selectSymbol(row.dataset.symbol);
    });
    $("symbolSelect").addEventListener("change", (event) => selectSymbol(event.target.value));

    $("rangeTabs").addEventListener("click", (event) => {
      const button = event.target.closest("[data-range]");
      if (!button) return;
      app.range = Number(button.dataset.range) || 60;
      document.querySelectorAll(".range-btn").forEach((item) => item.classList.toggle("active", item === button));
      renderChart();
    });

    $("chartBox").addEventListener("mousemove", showTooltip);
    $("chartBox").addEventListener("mouseleave", () => { $("chartTooltip").classList.add("hidden"); });

    let resizeTimer = 0;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (app.data) renderChart();
      }, 150);
    });

    document.addEventListener("keydown", (event) => {
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey) return;
      const tag = (event.target && event.target.tagName) || "";
      if (["INPUT", "SELECT", "TEXTAREA", "BUTTON"].includes(tag)) return;
      if (event.key === "ArrowRight") {
        event.preventDefault();
        advanceSession();
      }
    });
  }

  bindEvents();
  loadState();
})();
