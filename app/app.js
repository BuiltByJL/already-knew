const $ = id => document.getElementById(id);
const MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"];
const WORD = { H: "Higher", L: "Lower", "?": "No clear answer" };
const month = m => `${MONTHS[+m.slice(5) - 1]} ${m.slice(0, 4)}`;
const pct = x => `${Math.round(100 * x)}%`;
const pct1 = x => `${(100 * x).toFixed(1)}%`;
const pts = x => `${x < 0 ? "−" : "+"}${Math.abs(100 * x).toFixed(1)}`;
const back = (m, n) => { const t = +m.slice(0, 4) * 12 + +m.slice(5) - 1 - n; return `${Math.floor(t / 12)}-${String(t % 12 + 1).padStart(2, "0")}`; };
const score = { you: 0, hidden: 0, named: 0, rounds: 0 };
const seen = new Set();
let row, guess, changed = 0;

function pick() {
  // Take turns between months the AI could have read about and months it could not.
  const before = score.rounds % 2 === 0;
  const all = DATA.rows.filter(r => (r[1] < DATA.cutoff) === before);
  let pool = all.filter(r => !seen.has(r[0] + r[1]));
  if (!pool.length) { all.forEach(r => seen.delete(r[0] + r[1])); pool = all; }  // Every month played: start over.
  return pool[Math.floor(Math.random() * pool.length)];
}

function bars(open) {
  const [s, target] = row;
  const put = (id, text) => { const b = document.createElement("span"); b.className = "bar" + (open ? " lifted" : ""); b.textContent = open ? text : "x".repeat(id === "market" ? 18 : 24); if (!open) { b.setAttribute("role", "img"); b.setAttribute("aria-label", "hidden"); } $(id).replaceChildren(b); };
  put("market", DATA.names[s]);
  put("months", `${month(back(target, 12))} to ${month(back(target, 1))}`);
}

function chart(open) {
  const v = row[2], shown = open ? v : v.slice(0, 12), lo = Math.min(...shown), hi = Math.max(...shown), pad = (hi - lo) * .12 || 1;
  const X = i => 14 + i * 49, Y = n => 222 - (n - lo + pad) / (hi - lo + 2 * pad) * 200;
  const p = shown.slice(0, 12).map((n, i) => `${X(i)},${Y(n)}`).join(" ");
  const up = row[3] === "H", color = up ? "#0b6b4f" : "#b3261e";
  let s = `<line x1="0" x2="640" y1="226" y2="226" stroke="#c9cdd2"/><polyline points="${p}" fill="none" stroke="#17181a" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(11)}" cy="${Y(v[11])}" r="6" fill="#17181a"/>`;
  s += open ? `<line x1="${X(11)}" y1="${Y(v[11])}" x2="${X(12)}" y2="${Y(v[12])}" stroke="${color}" stroke-width="5"/><circle cx="${X(12)}" cy="${Y(v[12])}" r="8" fill="${color}"/>` : `<rect x="${X(12) - 20}" y="20" width="40" height="200" fill="#17181a"/>`;
  s += `<text x="14" y="250">${open ? month(back(row[1], 12)) : "Month 1"}</text><text x="626" y="250" text-anchor="end">${open ? month(row[1]) : "Month 13"}</text>`;
  $("chart").innerHTML = s;
  $("chart").setAttribute("aria-label", open ? `${DATA.names[row[0]]}. It went ${up ? "up" : "down"} in ${month(row[1])}.` : `A line of 12 monthly averages. It last moved ${row[4] === "H" ? "up" : "down"}. Month 13 is hidden.`);
  $("chartnote").textContent = open ? `${DATA.units[row[0]]}. Last two months: ${v[11]} then ${v[12]}.` : "A real monthly average. The last bar hides what happened next.";
}

function buttons(list, id = "buttons") {
  changed = performance.now();
  // Skip a tap that lands just after the buttons change. Keyboard presses have detail 0 and always count.
  const tap = act => e => { if (!e.detail || performance.now() - changed > 400) act(); };
  $(id).replaceChildren(...list.map(([text, act]) => { const b = document.createElement("button"); b.textContent = text; b.onclick = tap(act); return b; }));
}

// Move focus to the new heading, and scroll only if part of its panel is off screen.
function show(id) {
  $(id).focus({ preventScroll: true }); $(id).closest(".ask, #finish").scrollIntoView({ block: "nearest" });
}

function call(who, a, graded) {
  const li = document.createElement("li"), n = document.createElement("span"), r = document.createElement("span"), ok = a === row[3];
  n.textContent = who; r.textContent = WORD[a] + (graded ? (ok ? ", right" : ", wrong") : ""); if (graded) r.className = ok ? "right" : "wrong"; li.append(n, r); return li;
}

function start() {
  row = pick(); seen.add(row[0] + row[1]); bars(false); chart(false);
  $("step").textContent = "Will month 13 be higher or lower?"; $("calls").replaceChildren(); $("verdict").textContent = "";
  buttons([["Higher", () => blind("H")], ["Lower", () => blind("L")]]);
}

function blind(g) {
  guess = g; $("step").textContent = "The AI got the same months as numbers, name hidden";
  $("calls").replaceChildren(call("You", g), call("AI, name and dates hidden", row[5]));
  buttons([["Show the AI the name and dates", reveal]]); show("step");
}

function reveal() {
  bars(true); chart(true); score.rounds++; document.querySelector("h1 .bar").classList.add("lifted");
  if (guess === row[3]) score.you++; if (row[5] === row[3]) score.hidden++; if (row[6] === row[3]) score.named++;
  $("step").textContent = `It went ${row[3] === "H" ? "higher" : "lower"}`;
  $("calls").replaceChildren(call("You", guess, 1), call("AI, name and dates hidden", row[5], 1), call("AI, name and dates shown", row[6], 1));
  const could = row[1] < DATA.cutoff, flipped = row[5] !== row[6], right = row[6] === row[3], when = month(row[1]);
  const { hidden, named } = DATA.result.before, same = pct1(hidden) === pct1(named);
  const all = `One month proves nothing. Across all older months, it got ${same ? `${pct1(named)} right with or without the name and dates` : `${pct1(hidden)} right without the name and dates and ${pct1(named)} with them`}.`;
  const turn = `switched to the ${right ? "right" : "wrong"} answer once it saw the name and dates.`;
  $("verdict").textContent = could
    ? (flipped ? `The AI ${turn} ${when} is before its cutoff, so it ${right ? "may have remembered" : "could have read about it, but that didn’t help"}. ${all}` : `${when} is before the AI’s cutoff, so it could have read about this month. Its answer didn’t change. ${all}`)
    : `${when} is after the AI’s cutoff. It should not know this one.${flipped ? ` It ${turn} One month proves nothing.` : ""}`;
  $("tally").textContent = `Your rounds: ${score.rounds}. Right so far: you ${score.you}, AI hidden ${score.hidden}, AI shown ${score.named}.`;
  buttons([score.rounds === 5 ? ["See your five rounds", finish] : ["Next one", start]]); show("step");
}

function finish() {
  $("case").hidden = true; $("finish").hidden = false;
  $("scores").replaceChildren(...[["You", score.you], ["AI, name and dates hidden", score.hidden], ["AI, name and dates shown", score.named]].map(([who, n]) => {
    const li = document.createElement("li"), b = document.createElement("b"); b.textContent = `${n} of ${score.rounds}`; li.append(who, b); return li;
  }));
  $("found").textContent = `${$("finding").textContent}.`;
  buttons([["Keep playing", () => { $("finish").hidden = true; $("case").hidden = false; start(); show("step"); }]], "again"); show("done");
}

function results() {
  const r = DATA.result, b = r.before, a = r.after, m = r.gap_memory, v = r.verdict, clear = v === "STRONG" || v === "PROMISING";
  $("finding").textContent = clear ? "Seeing the name and dates helped more on months the AI could have read about"
    : v === "CONTROL FIRED" ? "Our safety check failed, so we make no claim about memory" : v.startsWith("OPPOSITE") ? "Seeing the name and dates helped less on months the AI could have read about" : "The test can’t tell whether memory helped this AI";
  $("findingtext").textContent = `We scored the same AI on ${(b.n + a.n).toLocaleString("en-US")} questions, asked in two main ways. On months before its cutoff, ${Math.abs(b.named - b.hidden) < .0005 ? "showing the name and dates made no difference to its score" : `showing the name and dates changed its score by ${pts(b.named - b.hidden)} points`}. On later months the change was ${pts(a.named - a.hidden)} points. The difference is too uncertain to call.`;
  if (clear) $("findingtext").textContent = $("findingtext").textContent.replace(" The difference is too uncertain to call.", "");
  const z = r.quiz_memory;
  $("quiztext").textContent = `We also gave it a quiz with no chart data at all, just the market’s name and the month. It got ${pct1(b.quiz)} right on older months and ${pct1(a.quiz)} on later ones. That gap of ${pts(z.value)} points (95% range ${pts(z.low)} to ${pts(z.high)}) fits the AI knowing something about the past, but this was a side check, so it is a clue and not proof. When the names and dates came with a chart, they didn’t raise its score on older months.`;
  $("ruletext").textContent = `The simple rule “last month’s direction continues” beat every chart version of the AI in both periods, with ${pct1(b.carry_on_rule)} on older months and ${pct1(a.carry_on_rule)} on later ones. With the name and dates shown, the AI said “higher” only ${pct(b.said_higher.named)} of the time on older months.`;
  const X = v => 170 + (v - .4) / .3 * 440, rowsOut = [["2010 to", "Nov 2023", b, 88], ["2024 to", "Nov 2026", a, 198]];
  let s = [.4, .5, .6, .7].map(v => `<line x1="${X(v)}" x2="${X(v)}" y1="40" y2="246" stroke="${v === .5 ? "#55585e" : "#dfe2e5"}"/><text x="${X(v)}" y="272" text-anchor="middle">${pct(v)}</text>`).join("");
  for (const [t1, t2, d, y] of rowsOut) {
    s += `<text x="0" y="${y}" dy="-.25em">${t1}<tspan x="0" dy="1.2em">${t2}</tspan></text><line x1="${X(d.hidden)}" x2="${X(d.named)}" y1="${y}" y2="${y}" stroke="#17181a" stroke-width="5"/>${(h => `<rect x="${X(d.hidden) - h}" y="${y - h}" width="${2 * h}" height="${2 * h}" fill="#17181a"/>`)(Math.abs(d.named - d.hidden) < .01 ? 16 : 9)}<circle cx="${X(d.named)}" cy="${y}" r="11" fill="#f4c531" stroke="#17181a" stroke-width="3"/><path d="M${X(d.carry_on_rule)} ${y - 20}v40" stroke="#1d4fa3" stroke-width="4"/>`;
  }
  $("gap").innerHTML = s; $("gap").setAttribute("aria-label", `Up to the cutoff: hidden ${pct(b.hidden)}, shown ${pct(b.named)}. After: hidden ${pct(a.hidden)}, shown ${pct(a.named)}.`);
  const line = (n, k) => `<tr><th scope="row">${n}</th><td>${pct1(b[k])}</td><td>${pct1(a[k])}</td></tr>`;
  $("table").innerHTML = `<thead><tr><th scope="col">Right answers</th><th scope="col">Before the cutoff (${b.n.toLocaleString("en-US")})</th><th scope="col">After it (${a.n})</th></tr></thead><tbody>` + line("AI, name and dates hidden", "hidden") + line("AI, name and dates shown", "named") + line("AI, name shown but years hidden", "noyear") + line("AI, memory quiz with no chart data", "quiz") + line("Simple rule: same direction as last month", "carry_on_rule") + line("Always say higher", "always_higher") + "</tbody>";
  const p = r.control_placebo, f = r.control_false_dates, y = r.check_year_only, l = r.check_after_release, n = r.check_no_yield;
  const span = x => `${pts(x.value)} points (${pts(x.low)} to ${pts(x.high)})`;
  const list = [`Main number, the difference between the two changes: ${span(m)}. The brackets show the 95% range. The test and its pass marks were locked before the AI saw any question.`,
    `Safety check with a made-up 2016 cutoff: ${span(p)}. ${p.low > 0 || p.high < 0 ? "Failed: the range misses zero." : "Passed: the range includes zero."}`,
    `Safety check with ${f.n.toLocaleString("en-US")} charts from 2001 to 2009 under false dates: ${span(f)}. ${f.low > 0 ? "Failed: recent dates alone hurt the AI." : "Passed: recent dates alone didn’t clearly hurt the AI."}`,
    `Side check, removing only the years: ${span(y)}.`, `Side check, starting the later period in 2025: ${span(l)}.`, `Side check, leaving out the Treasury yield: ${span(n)}.`];
  $("range").replaceChildren(...list.map(s => { const e = document.createElement("li"); e.textContent = s; return e; }));
}

$("sample").hidden = !DATA.sample;
results(); start();
