const $ = (id) => document.getElementById(id),
  film = $("film");
const fmt = (v, n = 2) => v.toFixed(n).replace(".", ",");
const sec = (v) => (v === null ? "—" : fmt(v) + " s");
const pct = (v) => (v === null ? "—" : fmt(v * 100, 1) + " %");
const mean = (arr) =>
  arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : null;
const numeric = (a) => a.value !== null;
const main = clips.filter((c) => !c.neighbor),
  paired = clips.filter((c) => c.neighbor);
const unpaired = main.filter((c) => !paired.some((x) => x.pair === c.pair));
const repeats = ["llega", "detenida"].map((kind) =>
  unpaired.find((c) => c.case === kind),
);
const boundary = main.length + repeats.length;
let order,
  answers,
  item,
  attempts,
  attempt,
  running,
  ready,
  token = 0;

function shuffle(list) {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}
function start() {
  // Las dos exposiciones de una misma toma se separan por al menos cuatro videos.
  do {
    order = shuffle([...main, ...repeats]);
  } while (repeats.some((c) => order.lastIndexOf(c) - order.indexOf(c) < 5));
  order.push(...shuffle(paired));
  answers = [];
  for (const id of ["rest", "results"]) $(id).hidden = true;
  for (const id of ["body", "cards", "summary", "score"])
    $(id).replaceChildren();
  $("trial").hidden = false;
  $("title").textContent = "¿Cuándo vuelve el color?";
  $("progress").hidden = false;
  $("mode").checked = false;
  $("cut").value = "90";
  setMode();
  prepare();
}
function resetClock() {
  $("digits").textContent = "0,00 s";
  $("tick").textContent = "Iniciar reloj";
  $("tick").disabled = true;
}
function fail(message) {
  $("error").hidden = !message;
  $("error").textContent = message;
}
function draw(t) {
  if (!running || t !== token) return;
  if (attempt.first !== null && attempt.last === null)
    $("digits").textContent = sec(
      Math.max(0, film.currentTime - attempt.first),
    );
  requestAnimationFrame(() => draw(t));
}
function prepare() {
  const n = answers.length,
    blockB = n >= boundary;
  item = order[n];
  attempts = [];
  ready = false;
  running = false;
  token++;
  resetClock();
  fail("");
  $("play").disabled = false;
  $("play").textContent = "Reproducir video";
  $("mode").disabled = false;
  $("state").textContent = "Listo";
  $("reply").hidden = true;
  $("hint").hidden = false;
  $("seconds").value = "";
  $("block").textContent = blockB ? "Serie B" : "Serie A";
  $("position").textContent =
    "Toma " +
    (1 + n - (blockB ? boundary : 0)) +
    " de " +
    (blockB ? paired.length : boundary);
  $("progress").innerHTML = order
    .map(
      (_, i) =>
        '<i class="' + (i < n ? "done" : i === n ? "now" : "") + '"></i>',
    )
    .join("");
  film.src = item.src;
  film.load();
  window.scrollTo(0, 0);
}
function setMode() {
  $("timer").hidden = $("manual").hidden = !$("mode").checked;
}
$("mode").onchange = setMode;
$("play").onclick = async () => {
  if (running) return;
  const t = ++token;
  running = true;
  ready = false;
  attempt = {
    mode: $("mode").checked ? "visible" : "mental",
    first: null,
    last: null,
    complete: false,
  };
  resetClock();
  fail("");
  $("seconds").value = "";
  $("reply").hidden = true;
  $("hint").hidden = false;
  $("mode").disabled = true;
  $("play").disabled = true;
  $("state").textContent = "Preparando";
  $("play").textContent = "En reproducción";
  film.currentTime = 0;
  film.playbackRate = 1;
  if (matchMedia("(max-width:680px)").matches)
    $("trial").scrollIntoView({block:"start"});
  try {
    await film.play();
    if (t !== token) return;
    attempts.push(attempt);
    $("tick").disabled = attempt.mode !== "visible";
    $("state").textContent = "Observa";
    draw(t);
  } catch (e) {
    if (t !== token) return;
    interrupted("No se pudo reproducir el video. Prueba en Chrome o Safari.");
  }
};
function interrupted(message) {
  film.pause();
  running = false;
  token++;
  resetClock();
  $("play").disabled = false;
  $("play").textContent = "Volver a intentar";
  $("state").textContent = "En pausa";
  fail(message);
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden && running)
    interrupted("La pestaña se ocultó. Repite la toma completa.");
});
$("tick").onclick = () => {
  if (
    !running ||
    film.paused ||
    attempt.mode !== "visible" ||
    attempt.last !== null
  )
    return;
  if (attempt.first === null) {
    attempt.first = film.currentTime;
    $("tick").textContent = "Detener reloj";
  } else {
    attempt.last = film.currentTime;
    const total = attempt.last - attempt.first;
    $("digits").textContent = sec(total);
    $("tick").disabled = true;
    $("seconds").value = fmt(total);
  }
};
film.onended = () => {
  if (!running) return;
  running = false;
  ready = true;
  attempt.complete = true;
  $("tick").disabled = true;
  if (attempt.first !== null && attempt.last === null)
    $("digits").textContent = sec(film.currentTime - attempt.first);
  $("reply").hidden = false;
  $("hint").hidden = true;
  $("play").textContent = "Volver a ver";
  $("play").disabled = false;
  $("state").textContent = "Video completo";
  if (matchMedia("(max-width:680px)").matches)
    $("reply").scrollIntoView({block:"nearest"});
};
function record(kind, value = null) {
  if (!ready || running) return;
  ready = false;
  const previous = answers.find((a) => a.item.pair === item.pair);
  const group = item.neighbor
    ? "vecino"
    : previous
      ? "repetición"
      : "principal";
  answers.push({
    item,
    group,
    value,
    kind,
    attempts,
    attempt,
    original: previous?.index ?? null,
    index: answers.length + 1,
  });
  if (answers.length === order.length) finish();
  else if (answers.length === boundary) {
    $("trial").hidden = true;
    $("rest").hidden = false;
    $("position").textContent = "14 de 14";
    $("progress").children[boundary - 1].className = "done";
    window.scrollTo(0, 0);
  } else prepare();
}
$("next").onclick = () => {
  $("rest").hidden = true;
  $("trial").hidden = false;
  prepare();
};
$("reply").onsubmit = (e) => {
  e.preventDefault();
  const s = $("seconds").value.trim().replace(",", ".");
  if (
    !/^\d{1,2}(\.\d{1,3})?$/.test(s) ||
    Number(s) <= 0 ||
    Number(s) > film.duration
  ) {
    fail(
      "Escribe un número positivo de segundos dentro de la duración del video.",
    );
    return;
  }
  record("cifra", Number(s));
};
$("no").onclick = () => record("sin recuperación");
$("unsure").onclick = () => record("duda");

const code = (a) =>
  a.index <= boundary ? "A" + a.index : "B" + (a.index - boundary);
const pairedAnswer = (a) => answers[a.original - 1];
const reference = (x) =>
  x.T !== null
    ? sec(x.T)
    : x.case === "nula"
      ? "Sin blanqueamiento"
      : "Tope " + pct(x.limit);
function atStop(a) {
  const stop = a.attempt.last;
  if (stop === null || !a.item.recovery || stop < a.item.start) return null;
  const index = Math.floor((stop - a.item.start) * 30 + 1e-7);
  return a.item.recovery[index] ?? null;
}
function errors(group, threshold) {
  return group
    .filter((a) => numeric(a) && a.item.crossings[threshold] !== null)
    .map((a) => Math.abs(a.value - a.item.crossings[threshold]));
}
function view() {
  const threshold = Number($("cut").value).toFixed(1);
  const lbl = threshold.replace(".", ",") + " %";
  $("chosen").textContent = "Cruce al " + lbl;
  $("cutLabel").value = lbl;
  const primary = answers.filter((a) => a.group === "principal");
  const target = primary.filter((a) => a.item.T !== null);
  const diff = errors(target, threshold);
  const partial = primary.filter(
    (a) => a.item.case === "detenida" && a.item.crossings[threshold] !== null,
  );
  const total = target.filter(
    (a) => a.item.crossings[threshold] !== null,
  ).length;
  $("score").textContent =
    total +
    " de 8 alcanzan el corte. " +
    diff.length +
    " con cifra. Diferencia absoluta media de " +
    sec(mean(diff)) +
    ". También lo alcanzan " +
    partial.length +
    " de los 2 controles parciales.";
  $("body").innerHTML = answers
    .map((a) => {
      const v = a.item;
      return (
        "<tr><td>" +
        code(a) +
        "</td><td>" +
        (numeric(a) ? sec(a.value) : a.kind) +
        "</td><td>" +
        reference(v) +
        "</td><td>" +
        sec(v.crossings[threshold]) +
        "</td><td>" +
        pct(atStop(a)) +
        "</td><td>" +
        (a.original === null ? "—" : code(pairedAnswer(a))) +
        "</td></tr>"
      );
    })
    .join("");
}
$("cut").oninput = view;
$("restore").onclick = () => {
  $("cut").value = "90";
  view();
};
function finish() {
  $("trial").hidden = true;
  $("results").hidden = false;
  $("progress").hidden = true;
  $("position").textContent = "20 de 20";
  $("title").textContent = "Tus tiempos y el simulador";
  $("block").textContent = "Ambas series";
  const primary = answers.filter((a) => a.group === "principal");
  const diff = errors(primary, "90.0");
  const count = (kind) =>
    primary.filter((a) => numeric(a) && a.item.case === kind).length;
  $("cards").innerHTML = [
    [
      sec(mean(diff)),
      "Diferencia absoluta media en " + diff.length + " cifras frente al T90",
    ],
    [
      diff.filter((d) => d < 0.5 - 1e-9).length + " / 8",
      "Tomas con diferencia inferior a 0,5 s",
    ],
    [count("nula") + " / 2", "Cifras sin blanqueamiento"],
    [count("detenida") + " / 2", "Cifras con retorno parcial"],
  ]
    .map(
      ([value, label]) =>
        "<div><b>" + value + "</b><small>" + label + "</small></div>",
    )
    .join("");
  const pairedSummary = (group) => {
    const rows = answers.filter((a) => a.group === group);
    const diffs = rows
      .filter((a) => numeric(a) && numeric(pairedAnswer(a)))
      .map((a) => Math.abs(a.value - pairedAnswer(a).value));
    return (
      diffs.length +
      " de " +
      rows.length +
      " pares con dos cifras. Diferencia absoluta media de " +
      sec(mean(diffs)) +
      "."
    );
  };
  $("summary").textContent =
    "La serie A incluía dos repeticiones. " +
    pairedSummary("repetición") +
    " En la serie B añadimos un cambio de color a un dedo vecino. " +
    pairedSummary("vecino");
  view();
  window.scrollTo(0, 0);
}
$("export").onclick = () => {
  if (answers.length !== order.length) return;
  const thresholds = Object.keys(main[0].crossings).sort(
    (a, b) => Number(a) - Number(b),
  );
  const rows = [
    [
      "toma",
      "id_sintetico",
      "metodo",
      "respuesta",
      "estimacion_s",
      "T90_simulado_s",
      "tope_fraccion",
      "error_s",
      "retirada_s",
      "inicio_reloj_s",
      "fin_reloj_s",
      "reproducciones",
      "serie_toma",
      "grupo",
      "caso",
      "par",
      "toma_original",
      "duracion_reloj_s",
      "inicio_menos_retirada_s",
      "fin_menos_retirada_s",
      "fraccion_al_detener",
      "ajuste_al_reloj_s",
      "intentos_json",
      ...thresholds.map((k) => "cruce_" + k.replace(".", "_") + "_s"),
    ],
  ];
  for (const a of answers) {
    const x = a.item,
      { first, last, mode } = a.attempt;
    rows.push([
      a.index,
      x.key,
      mode,
      a.kind,
      a.value,
      x.T,
      x.limit,
      x.T === null || !numeric(a) ? null : a.value - x.T,
      x.start,
      first,
      last,
      a.attempts.length,
      code(a),
      a.group,
      x.case,
      x.pair,
      a.original,
      last === null ? null : last - first,
      first === null ? null : first - x.start,
      last === null ? null : last - x.start,
      atStop(a),
      last === null || !numeric(a)
        ? null
        : a.value - Number((last - first).toFixed(2)),
      JSON.stringify(a.attempts),
      ...thresholds.map((k) => x.crossings[k]),
    ]);
  }
  const cell = (v) =>
    v === null
      ? ""
      : typeof v === "number"
        ? String(Number(v.toFixed(6))).replace(".", ",")
        : String(v).includes('"')
          ? '"' + v.replaceAll('"', '""') + '"'
          : v;
  const csv = rows.map((r) => r.map(cell).join(";")).join("\r\n");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob(["\uFEFF" + csv + "\r\n"], { type: "text/csv;charset=utf-8" }),
  );
  link.download = "Capilar-piloto447.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1500);
};
$("reset").onclick = () => {
  if (running) film.pause();
  $("confirm").showModal();
};
$("cancel").onclick = () => $("confirm").close("cancel");
$("again").onclick = () => $("confirm").close("again");
$("confirm").oncancel = (e) => {
  e.preventDefault();
  $("confirm").close("cancel");
};
$("confirm").onclose = () => {
  if ($("confirm").returnValue === "again") {
    film.pause();
    start();
  } else if (running)
    film.play().catch(() => interrupted("Vuelve a reproducir esta toma."));
};
$("absent").onclick = () => record("sin palidez visible");
start();
