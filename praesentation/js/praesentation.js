// Präsentation LF6: Navigation, Skalierung, Notizen und Diagramme aus den Daten der Demo.
// window.BERICHT kommt aus generiert/daten.js (erzeugt mit servicedesk.py → Menüpunkt 8).

const KATEGORIE_NAMEN = {
  konto: "Konto, Berechtigungen",
  email: "E-Mail, Outlook",
  drucker: "Drucker",
  netzwerk: "Netzwerk, Fernzugriff",
  software: "Software",
  hardware: "Hardware",
  datensicherung: "Datensicherung",
  sicherheit: "IT-Sicherheit",
  infrastruktur: "Server, Infrastruktur",
};

const folien = Array.from(document.querySelectorAll(".folie"));
const buehne = document.getElementById("buehne");
const notizen = document.getElementById("notizen");
const zoom = document.getElementById("zoom");
let aktuelleFolie = 0;

// ---------- Navigation ----------

function zeigeFolie(nummer) {
  aktuelleFolie = Math.max(0, Math.min(folien.length - 1, nummer));
  folien.forEach((folie, index) => folie.classList.toggle("aktiv", index === aktuelleFolie));
  history.replaceState(null, "", `#${aktuelleFolie + 1}`);
  aktualisiereKapitelleiste();
  zaehleZahlenHoch(folien[aktuelleFolie]);
  zeigeNotizen();
}

// ---------- Kapitelleiste ----------
// Jede Folie gehört zum Kapitel der letzten Kapitelfolie davor; Folien davor gehören zu „Einstieg“.

const kapitelJeFolie = [];
const kapitelListe = ["Einstieg"];
folien.forEach((folie) => {
  if (folie.dataset.kapitel) kapitelListe.push(folie.dataset.kapitel);
  kapitelJeFolie.push(kapitelListe[kapitelListe.length - 1]);
});

const kapitelleiste = document.getElementById("kapitelleiste");
const segmente = kapitelListe.map((name) => {
  const segment = element("div", "kapitel-segment");
  const spur = element("div", "spur");
  spur.append(element("div", "fuellung"));
  segment.append(spur, element("span", "", name));
  kapitelleiste.append(segment);
  return segment;
});

function aktualisiereKapitelleiste() {
  const folie = folien[aktuelleFolie];
  kapitelleiste.classList.toggle("versteckt", folie.classList.contains("titel"));
  const aktuellesKapitel = kapitelListe.indexOf(kapitelJeFolie[aktuelleFolie]);
  const folienImKapitel = kapitelJeFolie.map((kapitel, index) => ({ kapitel, index }))
    .filter((eintrag) => eintrag.kapitel === kapitelJeFolie[aktuelleFolie]);
  const position = folienImKapitel.findIndex((eintrag) => eintrag.index === aktuelleFolie) + 1;

  segmente.forEach((segment, index) => {
    segment.classList.toggle("erledigt", index < aktuellesKapitel);
    segment.classList.toggle("aktuell", index === aktuellesKapitel);
    const fuellung = segment.querySelector(".fuellung");
    fuellung.style.width = index === aktuellesKapitel ? `${(position / folienImKapitel.length) * 100}%` : "";
  });
}

// ---------- Animationen ----------

const bewegungReduziert = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Zahlen mit data-zielwert zählen beim Aufrufen der Folie von 0 hoch.
function zaehleZahlenHoch(folie) {
  folie.querySelectorAll("[data-zielwert]").forEach((feld) => {
    const ziel = Number(feld.dataset.zielwert);
    if (bewegungReduziert) {
      feld.textContent = prozent(ziel);
      return;
    }
    const start = performance.now();
    const dauer = 1100;
    function schritt(jetzt) {
      const fortschritt = Math.min(1, (jetzt - start) / dauer);
      const gebremst = 1 - Math.pow(1 - fortschritt, 3);
      feld.textContent = prozent(ziel * gebremst);
      if (fortschritt < 1) requestAnimationFrame(schritt);
    }
    requestAnimationFrame(schritt);
  });
}

// Kinder eines .gestaffelt-Containers bekommen ihre Position als --i (für die Verzögerung im CSS).
// Erst nach fuelleDiagramme aufrufen, weil dort weitere Kinder (Kacheln) entstehen.
function setzeStaffelung() {
  document.querySelectorAll(".gestaffelt").forEach((container) => {
    Array.from(container.children).forEach((kind, index) => kind.style.setProperty("--i", index));
  });
}

function zeigeNotizen() {
  const folie = folien[aktuelleFolie];
  const text = folie.querySelector(".notizen")?.textContent ?? "";
  notizen.innerHTML = "";
  const sprecher = document.createElement("span");
  sprecher.className = "sprecher";
  sprecher.textContent = `Sprecher: ${folie.dataset.sprecher ?? "–"}`;
  notizen.append(sprecher, document.createTextNode(text));
}

function skaliere() {
  const faktor = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
  buehne.style.transform = `translate(-50%, -50%) scale(${faktor})`;
}

document.addEventListener("keydown", (ereignis) => {
  if (zoom.classList.contains("offen")) {
    if (ereignis.key === "Escape") zoom.classList.remove("offen");
    return;
  }
  const taste = ereignis.key;
  if (["ArrowRight", "PageDown", " "].includes(taste)) zeigeFolie(aktuelleFolie + 1);
  else if (["ArrowLeft", "PageUp"].includes(taste)) zeigeFolie(aktuelleFolie - 1);
  else if (taste === "Home") zeigeFolie(0);
  else if (taste === "End") zeigeFolie(folien.length - 1);
  else if (taste.toLowerCase() === "n") notizen.classList.toggle("offen");
  else if (taste.toLowerCase() === "f") {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen();
  }
});

// Inhaltsverzeichnis: Klick springt zum Kapitel, die Foliennummer wird automatisch eingetragen.
document.querySelectorAll("[data-sprung]").forEach((eintrag) => {
  const ziel = folien.indexOf(document.getElementById(eintrag.dataset.sprung));
  if (ziel < 0) return;
  eintrag.querySelector(".agenda-seite").textContent = `ab Folie ${ziel + 1}`;
  eintrag.addEventListener("click", () => zeigeFolie(ziel));
});

document.querySelectorAll("img.epk").forEach((bild) => {
  bild.addEventListener("click", () => {
    zoom.querySelector("img").src = bild.src;
    zoom.classList.add("offen");
  });
});
zoom.addEventListener("click", () => zoom.classList.remove("offen"));

// ---------- Diagramme ----------

function prozent(wert) {
  return wert === null || wert === undefined ? "–" : `${wert.toFixed(1).replace(".", ",")} %`;
}

function element(tag, klasse, text) {
  const neu = document.createElement(tag);
  if (klasse) neu.className = klasse;
  if (text !== undefined) neu.textContent = text;
  return neu;
}

// Waagerechte Balken. eintraege: [{name, wert, anzeige}]; optionen: {maximum, ziel}
function balkenDiagramm(id, eintraege, optionen = {}) {
  const ziel = document.getElementById(id);
  if (!ziel) return;
  const maximum = optionen.maximum ?? Math.max(...eintraege.map((eintrag) => eintrag.wert), 1);

  for (const eintrag of eintraege) {
    const zeile = element("div", "balken-zeile");
    const spur = element("div", "balken-spur");
    const balken = element("div", "balken");
    balken.style.width = `${(eintrag.wert / maximum) * 100}%`;
    if (optionen.ziel !== undefined) {
      balken.classList.add(eintrag.wert >= optionen.ziel ? "ueber-ziel" : "unter-ziel");
      const linie = element("div", "ziellinie");
      linie.style.left = `${(optionen.ziel / maximum) * 100}%`;
      linie.dataset.text = `Ziel ${optionen.ziel} %`;
      spur.append(linie);
    }
    spur.prepend(balken);
    zeile.append(element("span", "", eintrag.name), spur,
                 element("span", "balken-wert", eintrag.anzeige ?? String(eintrag.wert)));
    ziel.append(zeile);
  }
}

// Ring als SVG: Bogen = Wert, Strich = Ziel. ziel === null bedeutet „ohne Ziel“ (neutrale Farbe).
function ring(wert, ziel) {
  const radius = 40;
  const umfang = 2 * Math.PI * radius;
  const zustand = ziel === null ? "neutral" : (wert >= ziel ? "erreicht" : "verfehlt");
  const winkel = ziel === null ? null : (ziel / 100) * 2 * Math.PI;
  const zielmarke = winkel === null ? "" :
    `<line class="zielmarke" x1="${50 + 33 * Math.cos(winkel)}" y1="${50 + 33 * Math.sin(winkel)}"
           x2="${50 + 47 * Math.cos(winkel)}" y2="${50 + 47 * Math.sin(winkel)}"/>`;
  const offset = umfang * (1 - (wert ?? 0) / 100);
  const vorlage = document.createElement("template");
  vorlage.innerHTML = `<svg class="ring" viewBox="0 0 100 100" aria-hidden="true">
      <circle class="hintergrund" cx="50" cy="50" r="${radius}"/>
      <circle class="wertbogen ${zustand}" cx="50" cy="50" r="${radius}"
              style="stroke-dasharray:${umfang};stroke-dashoffset:${offset};--umfang:${umfang}"/>
      ${zielmarke}
    </svg>`;
  return vorlage.content.firstElementChild;
}

function kachel(id, name, wert, ziel, untertitel) {
  const ohneZiel = ziel === null;
  const erreicht = !ohneZiel && wert !== null && wert >= ziel;
  const box = element("div", "kachel");
  const text = element("div");
  const zahl = element("div", "wert", prozent(wert));
  if (wert !== null) zahl.dataset.zielwert = wert;
  const zeile = ohneZiel
    ? element("div", "ziel", untertitel)
    : element("div", `ziel status-${erreicht ? "erreicht" : "verfehlt"}`,
              `Ziel mind. ${ziel} % · ${erreicht ? "erreicht" : "verfehlt"}`);
  text.append(element("div", "name", name), zahl, zeile);
  box.append(ring(wert, ziel), text);
  document.getElementById(id)?.append(box);
  return erreicht;
}

function setzeText(id, text) {
  const ziel = document.getElementById(id);
  if (ziel) ziel.textContent = text;
}

function anzahlEintraege(objekt, namen = {}) {
  return Object.entries(objekt).map(([schluessel, anzahl]) => ({
    name: namen[schluessel] ?? schluessel,
    wert: anzahl,
  }));
}

function fuelleDiagramme(bericht) {
  const ziele = bericht.ziele;
  document.querySelectorAll(".ziel-sla").forEach((feld) => (feld.textContent = ziele.sla_einhaltung_prozent));
  document.querySelectorAll(".ziel-fcr").forEach((feld) => (feld.textContent = ziele.fcr_prozent));
  document.querySelectorAll(".ziel-csat").forEach((feld) => (feld.textContent = ziele.csat_prozent));

  // Analyse der Tickets
  const anzahl = bericht.anzahl_tickets;
  const level = bericht.je_level;
  balkenDiagramm("diagramm-level", anzahlEintraege(level, { 1: "1st Level", 2: "2nd Level", 3: "3rd Level" }));
  balkenDiagramm("diagramm-typ", anzahlEintraege(bericht.je_typ));
  balkenDiagramm("diagramm-quelle", anzahlEintraege(bericht.je_quelle));
  balkenDiagramm("diagramm-kategorie", anzahlEintraege(bericht.je_kategorie, KATEGORIE_NAMEN)
    .sort((a, b) => b.wert - a.wert));
  setzeText("text-analyse",
    `${anzahl} Tickets: ${level["1"] ?? 0} lassen sich im 1st Level lösen, ${level["2"] ?? 0} brauchen den ` +
    `2nd Level und ${level["3"] ?? 0} den 3rd Level. ${bericht.changes} Tickets erfordern einen Change ` +
    `mit Wirtschaftlichkeitsprüfung. Die Aufgabe enthält also bewusst viele komplexe Fälle.`);

  // SLA-Ziele auf der SLA-Folie
  const liste = document.getElementById("liste-ziele");
  [["SLA-Einhaltung je Priorität", ziele.sla_einhaltung_prozent],
   ["First Contact Resolution", ziele.fcr_prozent],
   ["Kundenzufriedenheit (CSAT)", ziele.csat_prozent]].forEach(([name, wert]) => {
    liste.append(element("li", "", `${name}: mind. ${wert} %`));
  });

  // KPI 1: SLA-Einhaltung
  const sla = bericht.sla_einhaltung;
  const slaErreicht = kachel("kachel-sla", "SLA-Einhaltung gesamt", sla.quote, ziele.sla_einhaltung_prozent);
  balkenDiagramm("diagramm-sla", sla.je_prioritaet.map((zeile) => ({
    name: `${zeile.prioritaet} ${zeile.name}`,
    wert: zeile.quote ?? 0,
    anzeige: `${zeile.eingehalten}/${zeile.anzahl}`,
  })), { maximum: 100, ziel: ziele.sla_einhaltung_prozent });
  // Prioritäten mit sehr wenigen Tickets (z. B. 2 × P1) sind wenig aussagekräftig.
  const mitDaten = sla.je_prioritaet.filter((zeile) => zeile.anzahl > 0);
  const aussagekraeftig = mitDaten.filter((zeile) => zeile.anzahl >= 5);
  const schwaechste = [...(aussagekraeftig.length ? aussagekraeftig : mitDaten)]
    .sort((a, b) => a.quote - b.quote)[0];
  setzeText("text-sla", slaErreicht
    ? `Ziel erreicht. Wir beobachten weiter die schwächste Priorität (${schwaechste.prioritaet}: ${prozent(schwaechste.quote)}).`
    : `Ziel verfehlt. Am schwächsten ist ${schwaechste.prioritaet} (${schwaechste.name}) mit ` +
      `${prozent(schwaechste.quote)} bei ${schwaechste.anzahl} Tickets. Maßnahmen: Warnung bei 75 % der Frist, Standardanfragen über ` +
      `Self-Service und KI-Entwürfe schneller abarbeiten, Personaleinsatz prüfen.`);

  // KPI 2: FCR
  const fcr = bericht.fcr;
  const fcrErreicht = kachel("kachel-fcr", "First Contact Resolution", fcr.quote, ziele.fcr_prozent);
  const fcrErsterLevel = level["1"] ? Math.round((1000 * fcr.geloest) / level["1"]) / 10 : null;
  balkenDiagramm("diagramm-fcr", [
    { name: "Alle Tickets", wert: fcr.quote ?? 0, anzeige: prozent(fcr.quote) },
    { name: "Nur 1st-Level-Tickets", wert: fcrErsterLevel ?? 0, anzeige: prozent(fcrErsterLevel) },
  ], { maximum: 100, ziel: ziele.fcr_prozent });
  setzeText("text-fcr", fcrErreicht
    ? "Ziel erreicht. Wissensartikel weiter pflegen, damit es so bleibt."
    : `Ziel verfehlt (${fcr.geloest} von ${fcr.anzahl} Tickets). Bei den 1st-Level-Tickets liegt die Quote ` +
      `aber bei ${prozent(fcrErsterLevel)} – die Lücke kommt von den vielen komplexen Tickets. Maßnahmen: ` +
      `mehr Wissensartikel, Schulung, KI-Entwürfe im 1st Level (PS2).`);

  // KPI 3: CSAT
  const csat = bericht.csat;
  const csatErreicht = kachel("kachel-csat", "Kundenzufriedenheit", csat.quote, ziele.csat_prozent);
  balkenDiagramm("diagramm-csat", [5, 4, 3, 2, 1].map((punkte) => ({
    name: `${"★".repeat(punkte)}${"☆".repeat(5 - punkte)}`,
    wert: csat.verteilung[punkte] ?? 0,
  })));
  const ruecklauf = Math.round((100 * csat.anzahl) / anzahl);
  setzeText("text-csat", (csatErreicht
    ? `Ziel erreicht (${csat.positiv} von ${csat.anzahl} Bewertungen positiv). `
    : `Ziel verfehlt (${csat.positiv} von ${csat.anzahl} Bewertungen positiv). `) +
    `Rücklaufquote: ${ruecklauf} %. Jede Bewertung mit 1–3 Sternen löst einen Rückruf aus; ` +
    `Ursachen fließen in Schulung und Wissensartikel.`);

  // KPI-Übersicht: dieselben Werte noch einmal als Kacheln nebeneinander
  kachel("kpi-sla", "SLA-Einhaltung", sla.quote, ziele.sla_einhaltung_prozent);
  kachel("kpi-fcr", "First Contact Resolution", fcr.quote, ziele.fcr_prozent);
  kachel("kpi-csat", "Kundenzufriedenheit", csat.quote, ziele.csat_prozent);

  // Trefferquote der KI bzw. der Schlüsselwortsuche
  const treffer = bericht.trefferquote;
  // Je Merkmal stehen Codex und Schlüsselwortsuche direkt untereinander.
  const merkmale = [["kategorie", "Kategorie"], ["level", "Level"], ["prioritaet", "Priorität"]];
  const kurzname = (quelle) => (quelle === "Schlüsselwortsuche" ? "Suche" : quelle);
  balkenDiagramm("diagramm-treffer", merkmale.flatMap(([feld, merkmal]) => treffer.map((eintrag) => (
    { name: `${merkmal}: ${kurzname(eintrag.quelle)}`, wert: eintrag[feld] ?? 0, anzeige: prozent(eintrag[feld]) }
  ))), { maximum: 100 });
  const mitCodex = treffer.some((eintrag) => eintrag.quelle === "Codex");
  setzeText("text-treffer", mitCodex
    ? "Suche = Schlüsselwortsuche, die Ersatzlösung ohne KI. Gemessen mit der Demo: alle 53 Tickets automatisch eingeordnet und mit unserer Soll-Zuordnung verglichen."
    : "Bisher nur die Schlüsselwortsuche gemessen. Die Codex-Messung (Menüpunkt 7 mit „j“) ergänzt den Vergleich.");

  // Ergebnisfolie
  const kacheln = document.getElementById("kacheln-ergebnis");
  const ergebnisse = [
    ["SLA-Einhaltung", sla.quote, ziele.sla_einhaltung_prozent],
    ["First Contact Resolution", fcr.quote, ziele.fcr_prozent],
    ["Kundenzufriedenheit", csat.quote, ziele.csat_prozent],
  ];
  ergebnisse.forEach(([name, wert, zielwert], index) => {
    const id = `ergebnis-${index}`;
    kacheln.append(Object.assign(element("div"), { id }));
    kachel(id, name, wert, zielwert);
  });
  const besteTreffer = Math.max(...treffer.map((eintrag) => eintrag.kategorie ?? 0), 0);
  kacheln.append(Object.assign(element("div"), { id: "ergebnis-treffer" }));
  kachel("ergebnis-treffer", "Trefferquote Kategorie", besteTreffer, null, `${anzahl} Tickets ausgewertet`);

  // „Heute“-Werte für den geplanten Vorher-Nachher-Vergleich im Pilot
  setzeText("heute-fcr", prozent(fcr.quote));
  setzeText("heute-sla", prozent(sla.quote));
  setzeText("heute-csat", prozent(csat.quote));
  setzeText("text-datenstand", `Simulierte Beispieldaten · Datenstand ${bericht.erstellt ?? "unbekannt"}`);
}

// ---------- Start ----------

document.querySelectorAll(".seitenzahl").forEach((feld, index) => {
  feld.textContent = `${index + 1} / ${folien.length}`;
});

if (window.BERICHT) {
  fuelleDiagramme(window.BERICHT);
} else {
  document.querySelectorAll(".balken-diagramm").forEach((feld) => {
    feld.textContent = "Keine Daten: servicedesk.py starten und Menüpunkt 8 ausführen.";
  });
}

setzeStaffelung();

// Die Bedienhilfe verschwindet nach ein paar Sekunden.
setTimeout(() => document.getElementById("hilfe").classList.add("weg"), 4500);

window.addEventListener("resize", skaliere);
skaliere();
zeigeFolie(Number.parseInt(location.hash.slice(1), 10) - 1 || 0);
