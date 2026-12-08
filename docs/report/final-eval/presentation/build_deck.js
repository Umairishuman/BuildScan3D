// BuildScan 3D: FYP-1 final presentation, built as a structured pptxgenjs deck (theme, layouts, placeholders, sections).
//   NODE_PATH=<dir with pptxgenjs, react, react-dom, react-icons, sharp> node build_deck.js <img_dir> <out.pptx> [apply_theme.js]
// pptxgenjs cannot write theme colours, so they are written into ppt/theme/theme1.xml after the file is saved: by the given
// apply_theme.js (pptx skill, which also rejects scheme colours in hex-only options) or, without it, by writeThemeColors() below.
// Content: the text-only draft docs/final-submission/FYP1-FinalPresentation-F26-115-BuildScan3D.pptx (2026-12-02), updated to
// the final report of 2026-12-06. Every number is from the report or the run log (branch runs marked); run IDs are given on the
// slides or in the notes. Slides 12, 13 and the last backup slide: the featureless walls (scan_009), added 2026-12-08.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const [IMG, OUT, APPLY] = process.argv.slice(2);
const im = (f) => path.join(IMG, f);
const has = (f) => fs.existsSync(im(f));

// ---------- theme: blueprint navy and brand blue on white, concrete greys, one ochre for "not met" ----------
const THEME = {
  name: "BuildScan Blueprint",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "0F1B2D", lt1: "FFFFFF", dk2: "3D4A5C", lt2: "F2F4F7",
    accent1: "2563EB", accent2: "0F2A5F", accent3: "A9BEE8", accent4: "A8661A", accent5: "6B7588", accent6: "D9DEE7",
    hlink: "2563EB", folHlink: "0F2A5F",
  },
};
const X = THEME.colors; // hex, for options that take hex only (charts)
const GREY_BAR = "B8C1CF";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "BuildScan 3D: FYP-1 Final Evaluation";
pres.subject = "F26-115 BuildScan 3D";
pres.author = "Muhammad Tayyab, Muhammad Umair, Zaid Fareed";
pres.company = "FAST School of Computing";
const C = pres.SchemeColor;
const SH = pres.shapes;

// ---------- small helpers ----------
async function iconData(Comp, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { size: 256, color: "#" + hex }));
  const png = await sharp(Buffer.from(svg)).resize(256, 256, { fit: "contain", background: { r: 0, g: 0, b: 0, alpha: 0 } }).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}
async function aspect(file) { const m = await sharp(im(file)).metadata(); return m.width / m.height; }
// theme name and colour scheme into the saved deck (jszip comes with pptxgenjs); slot order as the schema wants it
async function writeThemeColors(file, theme) {
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  for (const [n, f] of Object.entries(zip.files)) if (f.dir) delete zip.files[n]; // no folder entries in the package
  const slots = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const scheme = `<a:clrScheme name="${theme.name}">` + slots.map((k) => `<a:${k}><a:srgbClr val="${theme.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  const parts = Object.keys(zip.files).filter((n) => /^ppt\/theme\/theme\d+\.xml$/.test(n));
  for (const n of parts) {
    const x = (await zip.file(n).async("string"))
      .replace(/<a:clrScheme [^>]*>[\s\S]*?<\/a:clrScheme>/, scheme)
      .replace(/(<a:theme [^>]*\bname=")[^"]*"/, `$1${theme.name}"`)
      .replace(/(<a:fontScheme name=")[^"]*"/, `$1${theme.name}"`);
    zip.file(n, x, { createFolders: false });
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

const T = (o) => Object.assign({ isTextBox: true, margin: 0, valign: "top", fontSize: 14, color: C.text2 }, o);
// keep numbers with their units (and "scan #7", "RTX 3070", "± 17") on one line: non-breaking spaces (Calibri has U+00A0)
const NB = " ";
const nb = (t) => typeof t !== "string" ? t : t
  .replace(/(\d) (?=(%|min\b|ms\b|s\b|m\b|m²|dB\b|GB\b|MB\b|mm\b|cm\b|FPS\b|°|px\b|times\b))/g, "$1" + NB)
  .replace(/\b(RTX|scan|scans|Python|Chapter|Appendix|and|of|level|v0\.3\.10|within|weeks?) (?=[#\d])/g, "$1" + NB)
  .replace(/± /g, "±" + NB).replace(/ → /g, NB + "→ ").replace(/ – /g, NB + "– ");
const nbt = (t) => Array.isArray(t) ? t.map((r) => Object.assign({}, r, { text: nb(r.text) })) : nb(t);
function text(s, t, o) { s.addText(nbt(t), T(o)); }
function bullets(s, items, o) {
  const runs = items.map((it, i) => ({ text: nb(it), options: { bullet: { indent: 15 }, breakLine: i < items.length - 1 } }));
  s.addText(runs, T(Object.assign({ paraSpaceAfter: 8 }, o)));
}
function card(s, x, y, w, h, name, fill) {
  s.addShape(SH.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill || C.background2 }, line: { type: "none" }, objectName: name });
}
function iconCircle(s, data, x, y, d, name) {
  s.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: C.accent1, transparency: 88 }, line: { type: "none" }, objectName: name + " circle" });
  const p = d * 0.26;
  s.addImage({ data, x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, altText: name, objectName: name + " icon" });
}
// status styles, one scheme for chips and table cells: done = navy on a navy tint, partly = ochre on an ochre tint,
// next = blue outline, open (not met) = ochre outline, na (planned / not measured) = grey
const TINT = { done: "DCE5F5", partly: "FBEFDF", na: "F2F4F7" };
const CHIP = {
  done: { fill: TINT.done, color: C.accent2 },
  partly: { fill: TINT.partly, color: C.accent4 },
  next: { fill: "FFFFFF", line: C.accent1, color: C.accent1 },
  open: { fill: "FFFFFF", line: C.accent4, color: C.accent4 },
  na: { fill: TINT.na, color: C.text2 },
};
function chip(s, x, y, w, label, kind, h = 0.3) {
  const st = CHIP[kind];
  s.addText(label, T({ shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.15, x, y, w, h, fontSize: 11.5, bold: true, color: st.color, align: "center", valign: "middle",
    fill: { color: st.fill }, line: st.line ? { color: st.line, width: 1.25 } : { type: "none" }, objectName: "status " + label }));
}
function pic(s, file, x, y, w, h, alt) {
  if (has(file)) s.addImage({ path: im(file), x, y, w, h, altText: alt, objectName: alt });
  else { card(s, x, y, w, h, "missing " + file); text(s, "[" + file + "]", { x, y: y + h / 2 - 0.2, w, h: 0.4, align: "center", color: C.accent5 }); }
}
function caption(s, t, x, y, w, h = 0.3) { text(s, t, { x, y, w, h, fontSize: 11.5, color: C.accent5 }); }
function stat(s, x, y, w, num, label, sub, o = {}) {
  const nh = o.nh || 0.62;
  text(s, num, { x, y, w, h: nh, fontSize: o.size || 36, bold: true, color: o.color || C.accent1, valign: "bottom" });
  text(s, label, { x, y: y + nh + 0.05, w, h: 0.3, fontSize: o.lsize || 14, bold: true, color: C.text1 });
  if (sub) text(s, sub, { x, y: y + nh + 0.37, w, h: o.subh || 0.5, fontSize: o.ssize || 12, color: C.text2 });
}
function head(s, kicker, title) {
  s.addText(kicker.toUpperCase(), { placeholder: "kicker", bullet: false });
  s.addText(title, { placeholder: "title" });
}
const thin = (c) => ({ type: "solid", pt: 0.75, color: c || X.accent6 });
const none = { type: "none" };
// a table: header row (bold, navy rule under it), body rows with thin rules; cells may be strings or {text, options}
function table(s, header, rows, o) {
  const fs_ = o.fontSize || 13;
  const hdr = header.map((h) => ({ text: h, options: { bold: true, color: C.text1, fontSize: fs_, border: [none, none, { type: "solid", pt: 1.25, color: X.accent2 }, none] } }));
  const body = rows.map((r) => r.map((c) => {
    const cell = typeof c === "string" ? { text: c, options: {} } : c;
    cell.text = nbt(cell.text);
    cell.options = Object.assign({ fontSize: fs_, color: C.text2, border: [none, none, thin(), none] }, cell.options || {});
    return cell;
  }));
  const m = o.pad || 0.07;
  const opt = { x: o.x, y: o.y, w: o.w, colW: o.colW, valign: "middle", margin: [m, 0.09, m, 0.09], autoPage: false, objectName: o.name };
  if (o.rowH) opt.rowH = o.rowH;
  s.addTable([hdr, ...body], opt);
}
function statusCell(label, kind) {
  const st = { done: { fill: TINT.done, color: C.accent2 }, partly: { fill: TINT.partly, color: C.accent4 },
    open: { fill: TINT.partly, color: C.accent4 }, na: { fill: TINT.na, color: C.text2 } }[kind];
  return { text: label, options: { bold: true, align: "center", fill: { color: st.fill }, color: st.color, fontSize: 12.5 } };
}
const idRun = (id, rest) => [{ text: id + "  ", options: { bold: true, color: C.accent1 } }, { text: rest, options: { bold: true, color: C.text1 } }];

async function main() {
  const ic = {};
  const ICONS = { phone: fa.FaMobileScreenButton, camera: fa.FaCameraRetro, cubes: fa.FaCubes, ruler: fa.FaRulerCombined, globe: fa.FaGlobe,
    server: fa.FaServer, chip: fa.FaMicrochip, layers: fa.FaLayerGroup, helmet: fa.FaHelmetSafety, target: fa.FaBullseye, flag: fa.FaFlagCheckered,
    vial: fa.FaVial, info: fa.FaCircleInfo, hourglass: fa.FaHourglassHalf, terminal: fa.FaTerminal, route: fa.FaRoute, users: fa.FaUsers,
    shield: fa.FaUserShield, clock: fa.FaClock, cloud: fa.FaCloudArrowUp };
  for (const [k, Comp] of Object.entries(ICONS)) ic[k] = await iconData(Comp, X.accent1);
  const logoA = await aspect("logo.png"), fastA = await aspect("fast.jpg");

  // ---------- layouts ----------
  const FOOT = "BuildScan 3D  ·  FYP-1 Final Evaluation  ·  F26-115";
  const footer = [
    { image: { path: im("logo.png"), x: 0.6, y: 6.98, w: 0.26 * logoA, h: 0.26 } },
    { text: { text: FOOT, options: { x: 0.6 + 0.26 * logoA + 0.12, y: 6.96, w: 7, h: 0.3, fontSize: 10, color: C.accent5, margin: 0, valign: "middle" } } },
  ];
  const slideNumber = { x: 11.93, y: 6.96, w: 0.8, h: 0.3, fontFace: "Calibri", fontSize: 10, color: X.accent5, align: "right" };
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.4, w: 12.13, h: 0.3, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2, margin: 0, valign: "middle" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.72, w: 12.13, h: 0.78, fontSize: 34, bold: true, color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
      ...footer,
    ],
    slideNumber,
  });
  pres.defineSlideMaster({
    title: "TITLE", background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 2.3, w: 6.3, h: 1.0, fontSize: 54, bold: true, color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
      { placeholder: { options: { name: "subtitle", type: "body", x: 0.7, y: 3.32, w: 6.3, h: 0.55, fontSize: 22, color: C.text2, margin: 0, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "SECTION", background: { color: X.lt2 },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.9, y: 2.55, w: 11.5, h: 0.32, fontSize: 13, bold: true, color: C.accent1, charSpacing: 2, margin: 0, valign: "middle" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 2.9, w: 11.5, h: 1.0, fontSize: 44, bold: true, color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.9, y: 3.95, w: 11.5, h: 0.5, fontSize: 18, color: C.text2, margin: 0, valign: "top" }, text: "" } },
      ...footer,
    ],
    slideNumber,
  });

  const add = (section) => pres.addSlide({ masterName: "CONTENT", sectionTitle: section });

  // ================= 1. Title =================
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Opening" });
  pic(s, "hero_site.jpg", 7.333, 0, 6.0, 7.5, "3D Gaussian Splatting model of a building under construction (scan 7)");
  text(s, "Our 3D model of a building under construction (scan #7)", { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.15, x: 7.62, y: 6.78, w: 4.75, h: 0.38,
    fontSize: 11.5, color: C.text1, align: "center", valign: "middle", fill: { color: C.background1, transparency: 8 }, line: { type: "none" }, objectName: "hero caption" });
  s.addImage({ path: im("logo.png"), x: 0.7, y: 0.7, w: 0.95 * logoA, h: 0.95, altText: "BuildScan 3D logo", objectName: "logo" });
  text(s, "FYP-1 FINAL EVALUATION  ·  F26-115", { x: 0.7, y: 1.95, w: 6.3, h: 0.32, fontSize: 13, bold: true, color: C.accent1, charSpacing: 2, valign: "middle" });
  s.addText("BuildScan 3D", { placeholder: "title" });
  s.addText("Measurable 3D room models from a phone video", { placeholder: "subtitle", bullet: false });
  const who = [["Muhammad Tayyab", "23I-0636"], ["Muhammad Umair", "23I-0662"], ["Zaid Fareed", "23I-0829"]];
  s.addText(who.flatMap(([n, r], i) => [{ text: n, options: { bold: true, color: C.text1 } }, { text: "   " + r, options: { color: C.accent5, breakLine: i < 2 } }]),
    T({ x: 0.7, y: 4.3, w: 6.2, h: 1.05, fontSize: 16, paraSpaceAfter: 4, objectName: "team" }));
  s.addText([{ text: "Supervisor  ", options: { color: C.accent5 } }, { text: "Mr. Furqan Nasir", options: { bold: true, color: C.text1 } }],
    T({ x: 0.7, y: 5.45, w: 6.2, h: 0.35, fontSize: 16, objectName: "supervisor" }));
  s.addImage({ path: im("fast.jpg"), x: 0.7, y: 6.32, w: 0.62 * fastA, h: 0.62, altText: "FAST logo", objectName: "FAST logo" });
  text(s, "FAST School of Computing\nNational University of Computer and Emerging Sciences, Islamabad", { x: 0.85 + 0.62 * fastA, y: 6.34, w: 5.6, h: 0.6, fontSize: 11.5, color: C.accent5, valign: "middle" });
  s.addNotes("0:15 · Umair. One sentence: an ordinary Android phone video becomes a metric, labelled 3D model of a room, with no LiDAR. The picture is our own model of a building under construction (scan #7), rendered in our web viewer.");

  // ================= 2. Project poster =================
  s = add("Opening");
  head(s, "The project", "Project poster: problem and objective");
  pic(s, "poster.jpg", 0.6, 1.72, 3.29, 5.04, "Project poster submitted on 15 November 2026");
  card(s, 4.25, 1.72, 4.09, 2.3, "problem card");
  iconCircle(s, ic.helmet, 4.5, 1.95, 0.55, "problem");
  text(s, "Problem", { x: 5.2, y: 2.0, w: 3.0, h: 0.45, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
  text(s, "Scanning a building's interior needs a LiDAR device or expert photogrammetry: both cost money and time. Construction companies, facility managers and students often have neither, but most people own an Android phone.",
    { x: 4.5, y: 2.65, w: 3.6, h: 1.3, fontSize: 13 });
  card(s, 8.64, 1.72, 4.09, 2.3, "objective card");
  iconCircle(s, ic.target, 8.89, 1.95, 0.55, "objective");
  text(s, "Objective", { x: 9.59, y: 2.0, w: 3.0, h: 0.45, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
  text(s, [{ text: "Turn an ordinary phone video into a metric, labelled 3D model of a room, with no LiDAR.", options: { bold: true, color: C.accent2, breakLine: true } },
    { text: "Our gap: the whole chain, video in, measurable model in the browser out, run by one command (related work: PocketGS [14], VIGS-SLAM [15]).", options: { color: C.text2 } }],
    { x: 8.89, y: 2.65, w: 3.6, h: 1.3, fontSize: 13, paraSpaceAfter: 5 });
  card(s, 4.25, 4.32, 8.48, 2.44, "since the poster card");
  iconCircle(s, ic.flag, 4.5, 4.55, 0.55, "since the poster");
  text(s, "Since the poster (15 November)", { x: 5.2, y: 4.6, w: 6.5, h: 0.45, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
  bullets(s, ["One automatic pipeline: it picks its own recipe and records why", "Web viewer: layers, mesh and measurement on the scan", "Smaller web files: .sog, 18–28 % below .spz"],
    { x: 4.5, y: 5.25, w: 3.95, h: 1.4, fontSize: 13, paraSpaceAfter: 5 });
  bullets(s, ["Server runs the new pipeline", "Featureless walls: camera path from the phone's sensors", "13 recordings; a second room checked against its drawing"],
    { x: 8.6, y: 5.25, w: 3.95, h: 1.4, fontSize: 13, paraSpaceAfter: 5 });
  s.addNotes("0:40 · Umair. Objective, problem, five steps (on the poster). The poster is the one submitted on 15 November; its numbers are of that date (hand-set recipe, one room). Metric3D on it has been replaced by Depth Anything 3. Since then: the automatic pipeline, the viewer with measurement, .sog files, the server on the new pipeline, the featureless-wall chain, and 13 recordings processed.");

  // ================= 3. Mid-evaluation feedback =================
  pres.addSection({ title: "Progress" });
  s = add("Progress");
  head(s, "Since the mid evaluation", "Mid-evaluation feedback and what we did");
  table(s, ["Feedback (4 Nov 2026)", "What we did, with evidence", "Status"], [
    [{ text: idRun("M1", "Processing time") }, "Training 42.5 → 28.2 min (R-062). GPU COLMAP: scan #6 183.8 → 148.2 min (R-059, R-101). A cap of 2048 features: cameras 167.1 → 17.3 min (R-235). Not measured on an RTX 4090.", statusCell("Partly", "partly")],
    [{ text: idRun("M2", "Viewer") }, "Worst frame while dragging 195 → 15 ms on a desktop (R-143); optional level of detail: median 33.3 → 16.7 ms (R-166). Not on a phone.", statusCell("Done", "done")],
    [{ text: idRun("M3", "File size") }, ".sog 18–28 % smaller than .spz (R-182); .spz 92 % smaller than the trained .ply (R-139).", statusCell("Done", "done")],
    [{ text: idRun("M4", "No hand tuning") }, "--auto is the default: it picks the recipe from the recording and records why (D-120, R-136).", statusCell("Done", "done")],
    [{ text: idRun("M5", "Server") }, "One GPU job at a time; a job is done only after its last stage (D-105). Phone upload end to end not tested.", statusCell("Partly", "partly")],
    [{ text: idRun("M6", "Design diagrams") }, "Redrawn from the current code (report Chapter 5, Appendix E).", statusCell("Done", "done")],
    [{ text: idRun("M7", "Reproducibility") }, "One set-up script, one command, every run logged. Repeats on our PCs, but scale moved 12 % between two runs of scan #2; not tried outside the team.", statusCell("Partly", "partly")],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [2.65, 7.98, 1.5], fontSize: 14, pad: 0.1, name: "mid evaluation actions" });
  s.addNotes("0:50 · Tayyab. The committee's feedback e-mail of 4 November 2026 asked for optimisation (M1 to M5), updated design diagrams (M6) and a reproducible implementation (M7). Say plainly what is partial: the time target is not met and was not measured on an RTX 4090; the phone upload was not tested end to end; scale changed by 12 % between two runs of scan #2. The 2048-feature cap was measured on scan #8 (R-235, branch run log).");

  // ================= 4. Iteration plan =================
  s = add("Progress");
  head(s, "Plan", "Iteration plan: two done, three in FYP-2");
  s.addShape(SH.LINE, { x: 1.3, y: 2.86, w: 10.7, h: 0, line: { color: C.accent6, width: 2 }, objectName: "timeline" });
  const its = [
    ["ITERATION 1", "Core pipeline", "to mid evaluation (19 Oct 2026)", "App, SfM and 3DGS pipeline, server, cloud mode, CI", "Done", "done"],
    ["ITERATION 2", "Pipeline to product", "20 Oct – 1 Dec 2026", "Automatic pipeline, layout, labels, mesh, floor plan, web viewer, compression, featureless walls", "Done", "done"],
    ["ITERATION 3A", "Phone to viewer", "FYP-2, weeks 1–4", "Phone to viewer, server security, unmeasured requirements", "Next", "next"],
    ["ITERATION 3B", "Rooms and speed", "FYP-2, weeks 5–8", "New rooms, semantics, layout, scale and processing time", "Planned", "na"],
    ["ITERATION 3C", "Users and release", "FYP-2, weeks 9–12", "User testing, deployment and final validation", "Planned", "na"],
  ];
  its.forEach(([k, name, when, goal, st, kind], i) => {
    const cx = 1.65 + i * 2.5, x = cx - 1.15;
    text(s, k, { x, y: 1.72, w: 2.3, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1, align: "center" });
    text(s, name, { x, y: 2.0, w: 2.3, h: 0.5, fontSize: 16, bold: true, color: C.text1, align: "center", valign: "middle" });
    const done = kind === "done";
    s.addShape(SH.OVAL, { x: cx - 0.17, y: 2.69, w: 0.34, h: 0.34, fill: { color: done ? C.accent2 : C.background1 },
      line: { color: done ? C.accent2 : (kind === "next" ? C.accent1 : C.accent5), width: 2 }, objectName: "node " + name });
    text(s, when, { x, y: 3.22, w: 2.3, h: 0.3, fontSize: 12, color: C.accent5, align: "center" });
    text(s, goal, { x, y: 3.55, w: 2.3, h: 1.35, fontSize: 13, align: "center" });
    chip(s, cx - 0.5, 4.95, 1.0, st, kind);
  });
  card(s, 0.6, 5.62, 5.92, 1.1, "ahead card");
  text(s, [{ text: "Ahead of plan  ", options: { bold: true, color: C.accent2 } }, { text: "viewer and measurement, layout, labels, mesh, floor plan, compression, automatic pipeline, featureless-wall chain" }],
    { x: 0.85, y: 5.75, w: 5.45, h: 0.85, fontSize: 13, valign: "middle" });
  card(s, 6.81, 5.62, 5.92, 1.1, "behind card");
  text(s, [{ text: "Behind plan  ", options: { bold: true, color: C.accent4 } }, { text: "RTX 4090 time, cloud mode on the new pipeline, tape sheets of more rooms, phone tests" }],
    { x: 7.06, y: 5.75, w: 5.45, h: 0.85, fontSize: 13, valign: "middle" });
  s.addNotes("0:35 · Zaid. Iteration 2 was planned for FYP-2 in the mid report; most of it was built in FYP-1. The FYP-2 iterations 3a to 3c are our proposal, with three validation gates (last slide).");

  // ================= 5. Work completed =================
  s = add("Progress");
  head(s, "Iteration 2", "Iteration 2: what each of us built");
  const team = [
    [ic.phone, "Muhammad Umair", "Capture app and server", ["Capture app v0.3.10: USB and Wi-Fi upload, live quality banner and coverage, signed releases",
      "Server on the new pipeline: one GPU job at a time, upload token", "Publishing with a 9.5 GB storage cap; GPU COLMAP build; run records"]],
    [ic.cubes, "Muhammad Tayyab", "Reconstruction pipeline", ["One automatic pipeline: cameras, depth priors, training, room layout, labels, mesh, floor plan",
      "Featureless walls: camera path from gyroscope, accelerometer and video tracks", "December: capped features (2048 per image), gyroscope-bias fix"]],
    [ic.layers, "Zaid Fareed", "Compression, web and tests", ["Label groups as .sog; splats scored by their effect on the image",
      "Viewer: level of detail, measurement markers, load-time measurements", "CI/CD and tests: 621 passed on Python 3.10–3.12"]],
  ];
  team.forEach(([icon, name, role, items], i) => {
    const x = 0.6 + i * 4.143;
    card(s, x, 1.72, 3.843, 4.35, "card " + name);
    iconCircle(s, icon, x + 0.3, 1.97, 0.7, name);
    text(s, name, { x: x + 1.15, y: 1.98, w: 2.55, h: 0.36, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
    text(s, role, { x: x + 1.15, y: 2.34, w: 2.55, h: 0.3, fontSize: 12.5, color: C.accent5 });
    bullets(s, items, { x: x + 0.3, y: 2.95, w: 3.3, h: 3.0, fontSize: 15, paraSpaceAfter: 12 });
  });
  iconCircle(s, ic.users, 0.6, 6.25, 0.45, "together");
  text(s, [{ text: "Together  ", options: { bold: true, color: C.text1 } }, { text: "web viewer with layers, mesh and measurement · live site with eight scans · every run and decision recorded (about 190 runs)" }],
    { x: 1.2, y: 6.25, w: 11.5, h: 0.45, fontSize: 13.5, valign: "middle" });
  s.addNotes("0:60 · Umair (capture, server), Tayyab (pipeline), Zaid (compression, web, tests), about 20 seconds each. The December items (2048-feature cap, gyroscope-bias fix) are in the branch run log of feature/robust-capture, after the run catalogue of the report was frozen.");

  // ================= 6. Architecture =================
  s = add("Progress");
  head(s, "System", "System architecture");
  const cols = [
    [ic.phone, "Phone", "Android app", [["ARCore capture", "video, poses, IMU, depth"], ["Live guidance", "quality banner, coverage map"], ["Upload and status", "USB, Wi-Fi, server search"]]],
    [ic.server, "Server", "FastAPI", [["Upload API", "upload token"], ["Jobs and GPU lock", "recipe, status, one job at a time"], ["Publishing", "storage cap 9.5 GB"]]],
    [ic.chip, "Pipeline", "GPU PC, one command", [["run_full.sh", "all stages, stage times"], ["Cameras and 3DGS", "COLMAP, priors, training"], ["Layout, labels, mesh, plan", "derived from the model"], ["Web export", "label groups as .sog"]]],
    [ic.globe, "Web", "Next.js site", [["Projects and dashboard", "published scans"], ["Splat viewer", "Three.js and Spark"], ["Measure and layers", "on the scan itself"], ["Object storage (R2)", "published bundles"]]],
  ];
  cols.forEach(([icon, name, sub, items], i) => {
    const x = 0.6 + i * 3.17;
    iconCircle(s, icon, x, 1.75, 0.6, name);
    text(s, name, { x: x + 0.72, y: 1.75, w: 1.9, h: 0.32, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
    text(s, sub, { x: x + 0.72, y: 2.07, w: 1.9, h: 0.28, fontSize: 12, color: C.accent5 });
    items.forEach(([t1, t2], j) => {
      const y = 2.62 + j * 0.98;
      card(s, x, y, 2.62, 0.84, name + " " + t1);
      text(s, [{ text: t1, options: { bold: true, color: C.text1, breakLine: true } }, { text: t2, options: { color: C.text2, fontSize: 12 } }],
        { x: x + 0.18, y: y + 0.08, w: 2.3, h: 0.68, fontSize: 13.5, valign: "middle" });
    });
    if (i < 3) s.addShape(SH.LINE, { x: x + 2.7, y: 2.05, w: 0.39, h: 0, line: { color: C.accent1, width: 1.75, endArrowType: "triangle" }, objectName: "flow arrow " + (i + 1) });
  });
  caption(s, "Upload over USB or Wi-Fi  →  one GPU job at a time  →  web bundle (.sog)  →  published to object storage. The RunPod (cloud) mode still runs the older recipe.", 0.6, 6.55, 12.13);
  s.addNotes("0:30 · Umair. Phone → server → one pipeline process → web bundle → viewer. Be clear that the RunPod cloud mode still runs the older recipe (open decision OD-7), and that a phone upload through the server has not been tested end to end.");

  // ================= 7. Pipeline =================
  s = add("Progress");
  head(s, "Pipeline", "From phone video to measurable model");
  const steps = [
    [ic.phone, "Capture", "Android app records video with ARCore poses and IMU data, with live quality and coverage guidance."],
    [ic.camera, "Cameras", "Structure from motion (COLMAP [2, 3]) with lens self-calibration; ARCore gives metric scale and gravity (Sim3 fit [4])."],
    [ic.cubes, "3D model", "3D Gaussian Splatting [1] (nerfstudio, gsplat [5, 6]) with depth priors (Depth Anything 3 [7]) and planar priors [8]."],
    [ic.ruler, "Understand", "Room layout, labels (Grounding DINO [9] and SAM [10], voted in 3D), TSDF mesh [11] and floor plan."],
    [ic.globe, "View", "Compressed bundle (.sog [12]) in our web viewer: layers, mesh and measurement."],
  ];
  steps.forEach(([icon, name, desc], i) => {
    const x = 0.6 + i * 2.47;
    iconCircle(s, icon, x, 1.8, 0.85, name);
    if (i < 4) s.addShape(SH.LINE, { x: x + 1.0, y: 2.225, w: 1.32, h: 0, line: { color: C.accent6, width: 1.5, endArrowType: "triangle" }, objectName: "step arrow " + (i + 1) });
    text(s, "STEP " + (i + 1), { x, y: 2.85, w: 2.25, h: 0.26, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
    text(s, name, { x, y: 3.1, w: 2.25, h: 0.4, fontSize: 18, bold: true, color: C.text1, valign: "middle" });
    text(s, desc, { x, y: 3.55, w: 2.25, h: 1.75, fontSize: 13 });
  });
  card(s, 0.6, 5.5, 5.92, 1.22, "one command card");
  iconCircle(s, ic.terminal, 0.85, 5.72, 0.55, "one command");
  text(s, [{ text: "One command", options: { bold: true, color: C.text1, breakLine: true } }, { text: "run_full.sh --auto runs every stage and picks the recipe from the recording; auto.json records why." }],
    { x: 1.55, y: 5.62, w: 4.8, h: 1.0, fontSize: 13, valign: "middle" });
  card(s, 6.81, 5.5, 5.92, 1.22, "featureless walls card");
  iconCircle(s, ic.route, 7.06, 5.72, 0.55, "featureless walls");
  text(s, [{ text: "Featureless walls", options: { bold: true, color: C.text1, breakLine: true } }, { text: "When images fail, the camera path comes from the gyroscope, the accelerometer and point tracks." }],
    { x: 7.76, y: 5.62, w: 4.8, h: 1.0, fontSize: 13, valign: "middle" });
  s.addNotes("0:45 · Tayyab. Five steps. The change of plan at the start (D-014): cameras come from the images, ARCore only gives metric scale and gravity, because ARCore re-anchors silently and has no lens model. Everything runs from one command; auto.json shows what was chosen and why. Numbers in brackets are the references at the end.");

  // ================= 8. Results: main room =================
  pres.addSection({ title: "Results" });
  s = add("Results");
  head(s, "Results · main room", "Main room: one command, measurable model");
  stat(s, 0.6, 1.8, 2.45, "106.1 min", "Video to web bundle", "240 s video, RTX 3070, automatic run (R-136)", { size: 34 });
  stat(s, 3.25, 1.8, 2.45, "24.61 dB", "PSNR, 62 held-out views", "cameras fixed; 25.33 dB with per-view pose alignment", { size: 34 });
  stat(s, 0.6, 4.05, 2.45, "0.822", "SSIM, same views", "0.835 aligned; our 0.85 target is not met", { size: 34 });
  stat(s, 3.25, 4.05, 2.45, "−1.86 %", "Room length vs tape", "6.575 m in the model, 6.700 m on the tape", { size: 34 });
  pic(s, "ui_measure.jpg", 5.95, 1.8, 6.78, 3.81, "Measurement tool in the web viewer, main room");
  caption(s, "Measurement tool in our web viewer, main room (4 December 2026).", 5.95, 5.7, 6.78);
  caption(s, "All numbers from one taped room (R-136). Held-out views are frames not used for training.", 0.6, 6.3, 12.13);
  s.addNotes("0:45 · Tayyab. One command took the 240-second video to a web bundle in 106.1 minutes on the RTX 3070 (86.0 minutes to the model). Quality on 62 held-out views: 24.61 dB with the test cameras fixed, 25.33 dB when each test camera may be aligned. Two honest points: SSIM is below our own 0.85 target, and the automatic model is less accurate in length (−1.86 %) than the older hand-tuned v3 (0.19 %).");

  // ================= 9. Metric accuracy =================
  s = add("Results");
  head(s, "Results · scale", "Metric accuracy: tape, drawing and site");
  s.addChart(pres.charts.BAR, [{ name: "Relative length error", labels: ["Main room, v3 model (tape, 4 lengths)", "Main room, automatic (tape, room length)", "Scan #8 house (drawing, 2 walls and a door)", "Target (NFR6)"], values: [0.19, 1.86, 2.7, 5] }], {
    x: 0.6, y: 1.72, w: 6.9, h: 4.85, barDir: "bar", catAxisOrientation: "maxMin", barGapWidthPct: 55,
    chartColors: [X.accent1, X.accent1, X.accent1, GREY_BAR],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0#" %"', dataLabelColor: X.dk1, dataLabelFontSize: 13, dataLabelFontFace: "+mn-lt", dataLabelFontBold: true,
    catAxisLabelColor: X.dk2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 6.2, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Relative length error (%)", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    objectName: "length error chart", altText: "Bar chart of relative length errors against the 5 percent target",
  });
  const sc = [
    ["Tape, main room", "v3 model: four lengths, mean 4.8 mm (0.19 %), worst 0.29 %. Automatic run: room length −1.86 %."],
    ["Drawing, scan #8", "House under construction: two walls and a door 2.2–3.3 % (mean 2.7 %)."],
    ["Construction site contact", "Assessed the models of scans #7 and #8 as within the 5 % margin (verbal; readings not written down)."],
    ["Where scale failed", "Scan #8 sensor route −71.8 % and scan #14 +32 % (later runs, rejected); scale moved 12 % between two runs of scan #2."],
  ];
  sc.forEach(([h, t], i) => {
    const y = 1.78 + i * 1.22;
    text(s, h, { x: 7.85, y, w: 4.88, h: 0.32, fontSize: 14.5, bold: true, color: i === 3 ? C.accent4 : C.text1 });
    text(s, t, { x: 7.85, y: y + 0.33, w: 4.88, h: 0.8, fontSize: 13 });
  });
  s.addNotes("0:40 · Tayyab. NFR6 asks for at most 5 % error. Checked three ways: the tape in the main room, the construction drawing of a second room (scan #8), and the construction site contact's verbal assessment of the two site recordings. The verbal check has no written readings, so we report no numbers for it. Say the failures too: two later runs had a wrong scale and were rejected, and the same recording run twice gave scales 12 % apart (cause not found).");

  // ================= 10. Construction site =================
  s = add("Results");
  head(s, "Results · construction site", "A building under construction (scan #7)");
  pic(s, "site_main.jpg", 0.6, 1.72, 7.4, 4.55, "3D Gaussian Splatting model of scan 7 in the web viewer");
  caption(s, "Our 3D Gaussian Splatting model of scan #7 in the web viewer (published bundle).", 0.6, 6.35, 7.4);
  const site = [
    ["1022 / 1023", "keyframes placed by SfM (automatic run R-226b)"],
    ["4.16–4.43 m", "four walls, closed layout; floor 18.37 m², height 3.19 m"],
    ["−1.45 %", "scale check: no correction needed (2σ 2.80 %)"],
    ["within 5 %", "construction site contact's verbal check of scans #7 and #8"],
  ];
  site.forEach(([n, l], i) => {
    const y = 1.72 + i * 1.12;
    text(s, n, { x: 8.35, y, w: 4.38, h: 0.5, fontSize: 28, bold: true, color: C.accent1, valign: "bottom" });
    text(s, l, { x: 8.35, y: y + 0.52, w: 4.38, h: 0.5, fontSize: 13 });
  });
  text(s, [{ text: "Gyroscope bias  ", options: { bold: true, color: C.text1 } }, { text: "The camera check first passed 35 of 1023 frames: ARCore stores an uncalibrated gyroscope (bias 2.6°/s on this phone). Subtracted: 1009 of 1023." }],
    { x: 8.35, y: 6.2, w: 4.38, h: 0.62, fontSize: 11.5, color: C.text2 });
  s.addNotes("0:45 · Tayyab. Scan #7 is a building under construction (Infinix phone, 269 s). Automatic run R-226b on 3 December: SfM placed 1022 of 1023 keyframes; the layout is closed with four walls of 4.16 to 4.43 m, 18.37 m² of floor and 3.19 m height; the scale check found no reason to correct the scale. The construction site contact checked the site recordings against the building and judged them within the 5 % margin, verbally. The run took 454.4 minutes because SfM ran twice (326.6 min); the 2048-feature cap (next slides) cuts that step. The picture is the published bundle of this recording.");

  // ================= 11. Mesh =================
  s = add("Results");
  head(s, "Results · construction site", "From splats to a mesh (scan #7)");
  ["3D Gaussian splats", "Mesh with colour", "Mesh geometry"].forEach((h, c) => text(s, h, { x: 0.6 + c * 4.14, y: 1.72, w: 3.85, h: 0.34, fontSize: 15, bold: true, color: C.text1 }));
  const mh = has("mesh_r1_c0.jpg") ? 3.85 / (await aspect("mesh_r1_c0.jpg")) : 1.94;
  [1, 2].forEach((r, ri) => [0, 1, 2].forEach((c) => pic(s, `mesh_r${r}_c${c}.jpg`, 0.6 + c * 4.14, 2.15 + ri * (mh + 0.2), 3.85, mh,
    `Scan 7, view ${r === 1 ? 90 : 180} degrees, ${["splat render", "coloured mesh", "mesh geometry"][c]}`)));
  caption(s, "Mesh stage of automatic run R-226b (3 December 2026), two of four views from the room centre. Black areas are holes: sky through the openings and surfaces the camera did not see. The mesh is not checked against a reference.",
    0.6, 2.15 + 2 * mh + 0.2 + 0.14, 12.13, 0.5);
  s.addNotes("0:20 · Tayyab. The mesh stage turns the splat model into a mesh (TSDF fusion of rendered depth). Left: the splat render; middle: the coloured mesh; right: the plain geometry. Bricks, planks and the window opening come through. Black areas are holes, e.g. the sky through the window. We have not measured the mesh against a reference.");

  // ================= 12. Featureless walls: the problem and the camera chain =================
  s = add("Results");
  head(s, "Results · featureless walls", "Featureless walls: the images give nothing to match");
  text(s, "SCAN_009: A 188-SECOND WALK PAST PLAIN WALLS", { x: 0.6, y: 1.72, w: 5.92, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  const fw = 1.91, fh = fw * 9 / 16;
  [["fl_frame1.jpg", "51.8 s"], ["fl_frame2.jpg", "55.2 s"], ["fl_frame3.jpg", "58.2 s"]].forEach(([f, t], i) => {
    const x = 0.6 + i * (fw + 0.095);
    pic(s, f, x, 2.08, fw, fh, "Video frame of a plain wall in scan_009 at " + t);
    text(s, t + "  ·  0 keypoints", { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.12, x: x + 0.09, y: 2.08 + fh - 0.37, w: 1.42, h: 0.28, fontSize: 10.5, color: C.text1,
      align: "center", valign: "middle", fill: { color: C.background1, transparency: 8 }, line: { type: "none" }, objectName: "frame chip " + (i + 1) });
  });
  caption(s, "Frames of the plain stretch: no keypoints, and ARCore has lost tracking.", 0.6, 2.08 + fh + 0.08, 5.92);
  [["87 of 5,629", "frames placed by normal SfM: no usable model (R-045)"],
    ["39 vs 797", "SIFT features per keyframe (median) where ARCore was lost, against the main room"],
    ["64 %", "of the walk without ARCore tracking: the phone's own tracking fails too (R-222b)"],
  ].forEach(([n, l], i) => {
    const y = 3.78 + i * 0.98;
    text(s, n, { x: 0.6, y, w: 2.45, h: 0.66, fontSize: 28, bold: true, color: C.accent1, valign: "middle" });
    text(s, l, { x: 3.15, y, w: 3.37, h: 0.66, fontSize: 13, valign: "middle" });
  });
  text(s, "WHAT WE BUILT: CAMERAS FROM THE PHONE'S SENSORS", { x: 6.83, y: 1.72, w: 5.9, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  const chain = [
    ["19 Nov", "Rotations from the gyroscope", "its bias found from far-apart frame pairs; first closed loop (R-071)"],
    ["20 Nov", "Sensor priors and video tracks", "gyroscope and accelerometer in the bundle adjustment; points tracked through the full video (R-078, R-080)"],
    ["22 Nov", "Loops closed with long-range pairs", "+0.96 dB on the same 63 held-out frames (R-096)"],
    ["28 Nov", "Route chosen by the pipeline", "the analyzer labels every 5 s window and picks this route (R-135); ALIKED features (R-145)"],
    ["2–3 Dec", "Visual-inertial bundle adjustment", "gyroscope, accelerometer and rolling shutter in one solve; first by hand (R-193), then a pipeline stage (R-200)"],
  ];
  const cy0 = 2.17, cstep = 0.9;
  s.addShape(SH.LINE, { x: 7.0, y: cy0 + 0.15, w: 0, h: cstep * (chain.length - 1), line: { color: C.accent6, width: 2 }, objectName: "chain line" });
  chain.forEach(([d, h, t], i) => {
    const y = cy0 + i * cstep, last = i === chain.length - 1;
    s.addShape(SH.OVAL, { x: 6.85, y, w: 0.3, h: 0.3, fill: { color: last ? C.accent1 : C.accent2 }, line: { type: "none" }, objectName: "chain node " + (i + 1) });
    text(s, d, { x: 7.32, y: y - 0.02, w: 0.95, h: 0.34, fontSize: 12.5, bold: true, color: C.accent1, valign: "middle" });
    text(s, [{ text: h, options: { bold: true, color: C.text1, breakLine: true } }, { text: t, options: { fontSize: 12, color: C.text2 } }],
      { x: 8.3, y: y - 0.02, w: 4.43, h: 0.86, fontSize: 14 });
  });
  s.addNotes("0:45 · Tayyab. Our research problem. scan_009 is a 188-second walk past long plain walls. Normal SfM placed 87 of 5,629 frames (R-045): no model. On the keyframes where ARCore was lost, SIFT finds a median of 39 features, against 797 in the main room (texture probe of 18 November, FEATURELESS_TRACKING_PLAN section 1.1); the three frames shown have none at all (frame check in the run log, R-121 correction). ARCore lost tracking for 64 % of the recording (R-222b), so the phone's own tracking does not help either. Over two weeks we built a camera chain that uses the gyroscope and the accelerometer where the images fail; every step was kept only if it raised the score on held-out frames. The dates are when each step first worked.");

  // ================= 13. Featureless walls: the result =================
  s = add("Results");
  head(s, "Results · featureless walls", "Featureless walls: one room instead of overlapping copies");
  const tl = 2.3, gx = [0.6, 0.6 + tl + 0.1], gy = [2.06, 2.06 + tl + 0.1];
  text(s, "FROM ABOVE, WALLS ONLY", { x: gx[0], y: 1.72, w: tl, h: 0.28, fontSize: 10.5, bold: true, color: C.accent1, charSpacing: 1 });
  text(s, "FROM THE ROOM CENTRE", { x: gx[1], y: 1.72, w: tl, h: 0.28, fontSize: 10.5, bold: true, color: C.accent1, charSpacing: 1 });
  [["before", "Before · 28 Nov · R-145", "na", "SfM cameras"], ["after", "After · 3 Dec · R-222b", "done", "visual-inertial cameras"]].forEach(([k, lab, kind, cam], r) => {
    pic(s, `fl_plan_${k}.jpg`, gx[0], gy[r], tl, tl, `scan_009 from above, walls only, camera path in blue: ${cam} (${lab})`);
    pic(s, `fl_view_${k}.jpg`, gx[1], gy[r], tl, tl, `scan_009 seen from the room centre: ${cam} (${lab})`);
    chip(s, gx[0] + 0.1, gy[r] + 0.1, 2.1, lab, kind, 0.3);
  });
  s.addChart(pres.charts.LINE, [{ name: "Held-out PSNR, test cameras fixed", labels: ["Hand-built chain\n25 Nov · R-128", "Automatic, ALIKED\n28 Nov · R-145", "Visual-inertial, by hand\n2 Dec · R-199", "Pipeline alone\n3 Dec · R-222b"],
    values: [20.77, 21.02, 22.91, 23.39] }], {
    x: 5.65, y: 1.72, w: 7.08, h: 3.05, chartColors: [X.accent1], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 10, lineDataSymbolLineColor: X.accent1,
    showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0.00", dataLabelColor: X.dk1, dataLabelFontSize: 13, dataLabelFontFace: "+mn-lt", dataLabelFontBold: true,
    catAxisLabelColor: X.dk2, catAxisLabelFontSize: 11.5, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    valAxisMinVal: 20, valAxisMaxVal: 24, valAxisMajorUnit: 1, valAxisLabelFormatCode: "0", valAxisLabelColor: X.accent5, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt", valAxisLineShow: false,
    valGridLine: { color: X.accent6, size: 0.75 }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Held-out PSNR (dB), test cameras fixed: the same 56 frames", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    objectName: "featureless progress chart", altText: "Line chart: held-out PSNR with the test cameras fixed rises from 20.77 dB (R-128) to 21.02, 22.91 and 23.39 dB (R-222b) on the same 56 frames",
  });
  [["6.6 → 1.6 px", "match error where the walk sees a place again after 15 s or more (median of 1034 pairs, R-193)", C.accent1],
    ["1000 of 1004", "frames confirmed by the camera check, from the raw video by the pipeline alone (R-222b)", C.accent1],
    ["≈ 5 %", "scale still uncertain: room height 2.88 m against 2.73 m (R-199); no tape in this room", C.accent4],
  ].forEach(([n, l, col], i) => {
    const x = 5.65 + i * 2.42;
    text(s, n, { x, y: 4.92, w: 2.3, h: 0.48, fontSize: 24, bold: true, color: col, valign: "bottom" });
    text(s, l, { x, y: 5.44, w: 2.3, h: 0.8, fontSize: 12 });
  });
  caption(s, "Room-centre views lie off the recorded path. R-222b needs --weak_sift and --vi_path, both still off by default, and scan_009 is our only featureless recording.",
    5.65, 6.32, 7.08, 0.45);
  s.addNotes("0:45 · Tayyab. Left: the same room from two automatic runs. On 28 November (R-145) the SfM cameras with ALIKED features put the walls down several times (top view) and the view from the room centre is ghosted. On 3 December (R-222b) the visual-inertial stage made the cameras agree: one room, a sharp view. Right: held-out PSNR with the test cameras fixed, on the same 56 frames for all four runs: 20.77, 21.02, 22.91 and 23.39 dB. R-222b's value on these 56 frames was computed on 8 December from its per-frame results (run log); on its own 63 frames it scores 23.76 dB, 25.76 with alignment. With alignment the four runs score 23.98 to 25.68 dB: alignment hides misplaced cameras, so we show the fixed-camera score. Limits, say them: one featureless recording; R-222b used two options that are off by default; its scale is about 5 % uncertain (no tape in that room) and its layout did not close (9 walls). R-222b is in the branch run log of feature/robust-capture, after the report's run catalogue was frozen.");

  // ================= 12. More rooms =================
  s = add("Results");
  head(s, "Results · more rooms", "13 recordings, about 190 runs");
  // three tiles when a third room picture exists, else two wider ones
  const third = has("room_lroom.jpg") ? ["room_lroom.jpg", "L-shaped room (scan #6)", "Infinix phone, 259.8 s"]
    : has("room_lab.jpg") ? ["room_lab.jpg", "Computer lab with a glass partition (scan #2)", "Infinix phone, 97 s"]
    : has("room_site.jpg") ? ["room_site.jpg", "Building under construction (scan #7)", "another view of the site model"] : null;
  const rooms = third ? [["room_class.jpg", "Classroom (scan #3)", "Infinix phone, 185 s"], ["room_main.jpg", "Main room", "realme phone, 240 s; the room with the tape sheet"], third]
    : [["room_class_w.jpg", "Classroom (scan #3)", "Infinix phone, 185 s"], ["room_main_w.jpg", "Main room", "realme phone, 240 s; the room with the tape sheet"]];
  const tw = third ? 3.85 : 5.92, th = third ? 2.6 : 2.9, tstep = third ? 4.14 : 6.21;
  rooms.forEach(([f, t1, t2], i) => {
    const x = 0.6 + i * tstep;
    pic(s, f, x, 1.72, tw, th, t1);
    text(s, t1, { x, y: 1.72 + th + 0.1, w: tw, h: 0.3, fontSize: 14, bold: true, color: C.text1 });
    text(s, t2, { x, y: 1.72 + th + 0.4, w: tw, h: 0.28, fontSize: 12, color: C.accent5 });
  });
  const ky = 1.72 + th + 0.93;
  text(s, "PLACES RECORDED", { x: 0.6, y: ky, w: 4, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  const tags = ["Main room (tape)", "Two bedrooms", "Computer lab with glass", "Classroom", "Tiered lecture hall", "L-shaped room", "Building under construction",
    "Bedroom under construction (drawing)", "Featureless walls", "Hall with seat rows", "First test rooms"];
  let tx = 0.6, ty = ky + 0.37;
  tags.forEach((t) => {
    const w = 0.3 + t.length * 0.083;
    if (tx + w > 12.73) { tx = 0.6; ty += 0.45; }
    text(s, t, { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.15, x: tx, y: ty, w, h: 0.34, fontSize: 12, color: C.text1, align: "center", valign: "middle",
      fill: { color: C.background2 }, line: { type: "none" }, objectName: "tag " + t });
    tx += w + 0.15;
  });
  s.addNotes("0:30 · Umair. The pipeline ran on 13 recordings (report table of recordings), in about 190 runs of the run log. Metric checks exist for two of them (tape, drawing) plus the site contact's verbal check; labels were scored on one room. Say that the lecture hall layout did not close; the featureless room was on the two slides before.");

  // ================= 13. Processing time =================
  s = add("Results");
  head(s, "Results · speed", "Processing time: where it goes, what we cut");
  s.addChart(pres.charts.BAR, [{ name: "Minutes", labels: ["Training", "SfM (cameras)", "Layout, labels, mesh, web", "Initialisation", "Other model stages", "Depth priors"], values: [32.9, 28.4, 20.1, 17.5, 5.3, 1.9] }], {
    x: 0.6, y: 1.72, w: 5.95, h: 4.05, barDir: "bar", catAxisOrientation: "maxMin", barGapWidthPct: 45, chartColors: [X.accent1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0" min"', dataLabelColor: X.dk1, dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: X.dk2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 40, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Main room, R-136: 106.1 min on an RTX 3070", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    objectName: "stage time chart", altText: "Bar chart of stage times of run R-136",
  });
  s.addChart(pres.charts.BAR, [
    { name: "Before", labels: ["Training (same model)", "Whole run, scan #6", "SfM, scan #8"], values: [42.5, 183.8, 167.1] },
    { name: "After", labels: ["Training (same model)", "Whole run, scan #6", "SfM, scan #8"], values: [28.2, 148.2, 17.3] }], {
    x: 6.85, y: 1.72, w: 5.88, h: 4.05, barDir: "col", barGrouping: "clustered", barGapWidthPct: 70, chartColors: [GREY_BAR, X.accent1],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", dataLabelColor: X.dk1, dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: X.dk2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 210, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: X.dk2,
    showTitle: true, title: "Measured speed-ups (minutes)", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    objectName: "speed-up chart", altText: "Column chart of three measured speed-ups, before and after",
  });
  caption(s, "Training: exact loss and colour fixes (R-062). Whole run: GPU COLMAP (R-059, R-101). SfM: SIFT capped at 2048 features per image; cameras within 4.1 mm and 0.128° (90th percentile) of the full solution (R-235).",
    0.6, 5.88, 12.13, 0.5);
  text(s, [{ text: "Target  ", options: { bold: true, color: C.accent4 } }, { text: "60 s of video in 15 min on an RTX 4090: not measured on a 4090. On our PCs a run takes 42–112 min (97–240 s videos)." }],
    { x: 0.6, y: 6.43, w: 12.13, h: 0.36, fontSize: 13, valign: "middle" });
  s.addNotes("0:40 · Umair. Left: where the 106.1 minutes of the main-room run go (86.0 minutes to the model, 20.1 after it). Right: three measured speed-ups. The 2048-feature cap was measured on scan #8 (R-235, branch run log) and is not yet in every run. The target of the proposal (15 minutes for a 60-second video on an RTX 4090) was never measured on a 4090: say so.");

  // ================= 14. Labels and web =================
  s = add("Results");
  head(s, "Results · labels and web", "Labels, compression and the web viewer");
  pic(s, "ui_layers.jpg", 0.6, 1.72, 7.3, 4.11, "Layer panel of the web viewer, main room");
  caption(s, "Layer panel of our web viewer (main room): floor, ceiling, walls, openings, switches, sockets, lights.", 0.6, 5.93, 7.3, 0.5);
  const web = [
    ["15 / 15", "detections correct; 15 of 17 fixtures found (main room, also used for tuning)"],
    ["92.3–92.8 %", "smaller web files than the trained models (.spz, R-139)"],
    ["18–28 %", ".sog smaller again than .spz (R-182)"],
    ["33.3 → 16.7 ms", "median drag frame on a laptop with level of detail (R-166)"],
  ];
  web.forEach(([n, l], i) => {
    const y = 1.72 + i * 1.08;
    text(s, n, { x: 8.3, y, w: 4.43, h: 0.46, fontSize: 26, bold: true, color: C.accent1, valign: "bottom" });
    text(s, l, { x: 8.3, y: y + 0.48, w: 4.43, h: 0.52, fontSize: 12.5 });
  });
  text(s, [{ text: "Live site  ", options: { bold: true, color: C.text1 } }, { text: "build-scan-3d.vercel.app", options: { color: C.accent1, hyperlink: { url: "https://build-scan-3d.vercel.app" } } }, { text: "  (eight published scans)", options: { color: C.text2 } }],
    { x: 8.3, y: 6.08, w: 4.43, h: 0.6, fontSize: 13 });
  s.addNotes("0:40 · Zaid. Labels: 15 of 15 detections correct and 15 of 17 fixtures found, but only on the room the rules were tuned on. Compression: the .spz web files are 92.3 to 92.8 % smaller than the trained models (renders about 36 dB from the trained model's, R-139); .sog is 18 to 28 % smaller again (R-182). Level of detail halves the median drag frame time on a laptop GPU; it is opt-in because measuring is up to 9 cm less exact with it, and it is not tested on a phone.");

  // ================= 15. Testing and limits =================
  pres.addSection({ title: "Evaluation" });
  s = add("Evaluation");
  head(s, "Testing", "What we tested, what still fails");
  const tcol = [
    [ic.vial, "Tested", ["CI: 621 passed, 1 skipped on Python 3.10, 3.11 and 3.12 (2 Dec 2026)", "38 test cases: 6 not executed, 2 incomplete, 4 partial",
      "Scale: tape (one room), drawing (one room), site contact (verbal)", "Labels scored on the main room only"]],
    [ic.info, "Known limits", ["Featureless walls: one recording, two options still off by default, scale ≈ 5 % uncertain", "Scale moved 12 % between two runs of scan #2; cause not found",
      "Above about 2 million Gaussians training no longer fits 8 GB: steps 0.14 s → 2–3.7 s", "L-shaped room: R-184 layout fix not yet re-run there"]],
    [ic.hourglass, "Not executed yet", ["Phone → server → viewer as one recorded run (TC-31)", "Processing time on an RTX 4090",
      "Viewer frame rate and quality-check time on a phone", "User acceptance test with the construction stakeholder"]],
  ];
  tcol.forEach(([icon, h, items], i) => {
    const x = 0.6 + i * 4.143;
    card(s, x, 1.72, 3.843, 5.0, "card " + h);
    iconCircle(s, icon, x + 0.3, 1.97, 0.6, h);
    text(s, h, { x: x + 1.05, y: 2.0, w: 2.6, h: 0.55, fontSize: 18, bold: true, color: C.text1, valign: "middle" });
    bullets(s, items, { x: x + 0.3, y: 2.85, w: 3.3, h: 3.7, fontSize: 15, paraSpaceAfter: 12 });
  });
  s.addNotes("0:45 · Zaid. Show the failures on purpose. CI was green on 2 December (run 46934557526). Of the 38 test cases, TC-1 to TC-3 (app on a device), TC-14, TC-31 and TC-32 were not executed; TC-36 and TC-38 are incomplete; TC-11, TC-12, TC-24 and TC-25 are partial. The GPU-memory limit is why the L-shaped room run (R-228b) stopped; a Gaussian budget is built but not tested.");

  // ================= 16. Requirements =================
  s = add("Evaluation");
  head(s, "Requirements", "Non-functional requirements: where we stand");
  table(s, ["Req.", "Target", "Measured", "Status"], [
    [{ text: "NFR1", options: { bold: true, color: C.accent1 } }, "Capture at ≥ 30 FPS", "28.9 FPS, 3.3 % gaps", statusCell("Not met", "open")],
    [{ text: "NFR2", options: { bold: true, color: C.accent1 } }, "Quality check < 16 ms per frame", "Not measured", statusCell("Not measured", "na")],
    [{ text: "NFR3", options: { bold: true, color: C.accent1 } }, "60 s video in 15 min on an RTX 4090", "71.9–112.5 min for 188–240 s videos on an RTX 3070; not measured on a 4090", statusCell("Untested", "na")],
    [{ text: "NFR4", options: { bold: true, color: C.accent1 } }, "Web files ≥ 60 % smaller", "92 % (.spz), 94–95 % (.sog) against the trained model; file size, not a phone transfer test", statusCell("Met", "done")],
    [{ text: "NFR5", options: { bold: true, color: C.accent1 } }, "≥ 30 FPS in a mid-range phone browser", "Desktop only: worst frame 15 ms; laptop with level of detail: median 16.7 ms", statusCell("Untested on a phone", "na")],
    [{ text: "NFR6", options: { bold: true, color: C.accent1 } }, "Measurement error ≤ 5 %", "0.19 % (v3) and −1.86 % (automatic) against the tape;\n2.2–3.3 % against the drawing of scan #8", statusCell("Met where checked", "done")],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [0.95, 3.65, 5.48, 2.05], fontSize: 15, pad: 0.13, name: "non-functional requirements" });
  s.addNotes("0:30 · Zaid. As in the report's table of non-functional requirements. Met: NFR4 as file size, NFR6 on the lengths that were checked. Not met: NFR1. Untested under the target condition: NFR3 (no RTX 4090) and NFR5 (no phone); NFR2 not measured.");

  // ================= 17. Form 10 =================
  s = add("Evaluation");
  head(s, "Form 10", "Panel action register: 10 done, 8 partly");
  const f10 = [
    ["A1", "Handling of scale", "Tayyab", "done"], ["A2", "Handling of drift", "Tayyab", "done"], ["A3", "Incomplete visual coverage", "Umair", "done"],
    ["A4", "Lighting variation and contrast", "Tayyab", "partly"], ["A5", "Low-texture surfaces", "Tayyab", "partly"], ["A6", "Reconstruction quality", "Tayyab", "done"],
    ["A7", "Capture scope and conditions", "Umair", "done"], ["A8", "Capture guidance, poor input", "Umair", "partly"], ["A9", "Scope as budget phone video", "Zaid", "done"],
    ["A10", "Edge devices and edge cases", "All three", "partly"], ["A11", "Feasibility; focus on implementation", "Team", "partly"],
    ["A12", "M1 Processing time", "Umair", "partly"], ["A13", "M2 Viewer", "Zaid", "done"], ["A14", "M3 File size", "Zaid", "done"],
    ["A15", "M4 No hand tuning", "Tayyab", "done"], ["A16", "M5 Server", "Umair", "partly"], ["A17", "M6 Design diagrams", "Zaid", "done"], ["A18", "M7 Reproducible implementation", "Zaid", "partly"],
  ];
  text(s, "PROPOSAL DEFENSE (RESULT 14 SEP 2026)", { x: 0.6, y: 1.72, w: 5.9, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  text(s, "MID EVALUATION (FEEDBACK 4 NOV 2026)", { x: 6.83, y: 1.72, w: 5.9, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  f10.forEach(([id, a, o, k], i) => {
    const left = i < 11, x = left ? 0.6 : 6.83, y = 2.12 + (left ? i : i - 11) * 0.415;
    text(s, id, { x, y, w: 0.55, h: 0.36, fontSize: 13, bold: true, color: C.accent1, valign: "middle" });
    text(s, a, { x: x + 0.58, y, w: 3.55, h: 0.36, fontSize: 13, color: C.text1, valign: "middle" });
    text(s, o, { x: x + 4.15, y, w: 0.85, h: 0.36, fontSize: 12, color: C.accent5, valign: "middle" });
    chip(s, x + 5.0, y + 0.04, 0.9, k === "done" ? "Done" : "Partly", k, 0.28);
    s.addShape(SH.LINE, { x, y: y + 0.39, w: 5.9, h: 0, line: { color: C.accent6, width: 0.5 }, objectName: "rule " + id });
  });
  card(s, 6.83, 5.2, 5.9, 1.45, "form 10 note");
  text(s, "Owners answer for each point, about six each; the last column of Form 10 is left blank for the panel. The full register with its evidence is the Form 10 appendix of the report.",
    { x: 7.08, y: 5.32, w: 5.4, h: 1.2, fontSize: 13, valign: "middle" });
  s.addNotes("0:25 · Umair. Eighteen actions: eleven from the proposal defense, seven from the mid evaluation. Ten done, eight partly. Partly means the work belongs to the FYP-2 plan. The register with evidence per row is the Form 10 appendix of the report.");

  // ================= 18. Form 13 =================
  s = add("Evaluation");
  head(s, "Form 13", "External tools, APIs and GenAI: disclosure");
  const ca = (t) => ({ text: t, options: { bold: true, color: C.accent2 } });
  const sp = (t) => ({ text: t, options: { color: C.accent5 } });
  table(s, ["Tool, API or model", "Used for", "Category"], [
    ["ARCore SDK", "capture: poses, depth, tracking", ca("Core-assist")],
    ["COLMAP 4.2 (own GPU build)", "structure from motion", ca("Core-assist")],
    ["nerfstudio 1.1.5, gsplat 1.4", "3DGS training", ca("Core-assist")],
    ["Depth Anything 3, Metric3D v2", "depth priors", ca("Core-assist")],
    ["Grounding DINO, SAM, CLIP", "fixture masks and checks", ca("Core-assist")],
    ["Spark 2.3.1 (Three.js), splat-transform", "browser rendering, .sog encoder", ca("Core-assist")],
    ["Open3D 0.19", "TSDF mesh", sp("Support")],
    ["FastAPI, Next.js, Vercel, R2, GitHub Actions", "server, web, hosting, CI", sp("Support")],
    ["Claude Code (Anthropic)", "code, tests, runs, records, report drafts", ca("Core-assist, L3")],
    ["Copilot, ChatGPT, Gemini", "completion, explanations, research", sp("Support, L1–L2")],
  ], { x: 0.6, y: 1.72, w: 8.6, colW: [3.6, 3.3, 1.7], fontSize: 13.5, pad: 0.05, rowH: [0.44, ...Array(10).fill(0.43)], name: "form 13 table" });
  card(s, 9.5, 1.72, 3.23, 4.74, "core replacement card");
  iconCircle(s, ic.shield, 9.75, 1.97, 0.6, "no core replacement");
  text(s, "No core-replacement", { x: 9.75, y: 2.72, w: 2.8, h: 0.4, fontSize: 17, bold: true, color: C.text1 });
  text(s, "No tool does the core work for us. Claude Code is core-assist at level L3: we set the goals, chose between the options (every decision records who decided), recorded the rooms and tape measurements, and read the results. Every change ran through CI (621 tests).",
    { x: 9.75, y: 3.2, w: 2.75, h: 3.1, fontSize: 14 });
  s.addNotes("0:25 · Zaid. The full sheet (Form 13 appendix) also lists ALIKED and LightGlue (optional, off by default), VGGT (one test, not in the product), the .spz encoder, RunPod and Kaggle, and the LaTeX template. Nothing is classed as core-replacement. Claude Code is core-assist L3; the AI-usage log in the report says how it was used, by module.");

  // ================= 19. Live demo =================
  pres.addSection({ title: "Demo and close" });
  s = add("Demo and close");
  head(s, "Demo", "Live demo");
  pic(s, "phone.jpg", 0.9, 1.72, 2.2, 5.01, "Capture screen of the BuildScan app with the quality banner");
  const demo = [["Record a corner: quality banner and coverage dots", "Umair"], ["Upload over USB to the server; job status", "Umair"], ["auto.json: what the pipeline chose and why", "Tayyab"],
    ["Viewer: main room with layers, mesh and fixtures", "Zaid"], ["Measure the room length against the tape (6.700 m)", "Zaid"], ["Viewer: featureless walk, shown without a room height", "Tayyab"]];
  demo.forEach(([t, w], i) => {
    const y = 1.78 + i * 0.73;
    text(s, String(i + 1), { shape: SH.OVAL, x: 3.75, y, w: 0.46, h: 0.46, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle", fill: { color: C.accent2 }, line: { type: "none" }, objectName: "step " + (i + 1) });
    text(s, t, { x: 4.4, y: y - 0.02, w: 6.85, h: 0.5, fontSize: 16, color: C.text1, valign: "middle" });
    text(s, w, { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.15, x: 11.38, y: y + 0.07, w: 1.35, h: 0.32, fontSize: 12, color: C.text2, align: "center", valign: "middle", fill: { color: C.background2 }, line: { type: "none" }, objectName: "presenter " + (i + 1) });
  });
  text(s, "Models are prepared beforehand: a run takes 42–112 min. If the live demo fails: the recorded demo video and the published scans on the live site.",
    { x: 3.75, y: 6.2, w: 8.98, h: 0.5, fontSize: 12.5, color: C.accent5 });
  s.addNotes("About 4 minutes, then questions. Follow docs/report/final-eval/DEMO_SCRIPT.md. Have the demo video ready. A run takes over an hour, so the processed result is prepared beforehand: say so. Read out whatever number the measurement shows; do not retry until it fits.");

  // ================= 20. Conclusion =================
  s = add("Demo and close");
  head(s, "Conclusion", "Where we stand, and the FYP-2 gates");
  text(s, "What works", { x: 0.6, y: 1.72, w: 5.9, h: 0.4, fontSize: 18, bold: true, color: C.text1 });
  bullets(s, ["One command turns a phone video into a measurable, labelled 3D model (106.1 min, main room)", "Within 5 % where checked: tape 0.19–1.86 %, drawing 2.2–3.3 %, site contact (verbal)",
    "13 recordings processed, including a building under construction (1022 of 1023 frames placed)",
    "Featureless walls: the pipeline alone now builds the plain-walled room (one recording, R-222b)"], { x: 0.6, y: 2.18, w: 5.9, h: 2.3, fontSize: 14, paraSpaceAfter: 8 });
  text(s, "What is open", { x: 0.6, y: 4.58, w: 5.9, h: 0.4, fontSize: 18, bold: true, color: C.accent4 });
  bullets(s, ["Phone-to-cloud run, RTX 4090 time and a user test", "Featureless walls beyond one recording; scale repeatability (12 % on one recording)", "Labels scored on one room only"],
    { x: 0.6, y: 5.04, w: 5.9, h: 1.7, fontSize: 14, paraSpaceAfter: 8 });
  text(s, "FYP-2 VALIDATION GATES", { x: 6.83, y: 1.78, w: 5.9, h: 0.3, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1 });
  const gates = [["W3", "A · Integration · Umair", "One recorded run from a real phone recording to the viewer, with no manual step (TC-31)."],
    ["W7", "B · Room tests · Tayyab", "At least 5 new rooms with tape sheets: median error within 5 %, no room above 10 %."],
    ["W10", "C · User acceptance · Zaid", "At least 5 users outside the team; at least 90 % of tasks completed."]];
  gates.forEach(([wk, h, t], i) => {
    const y = 2.2 + i * 1.5;
    card(s, 6.83, y, 5.9, 1.3, "gate " + wk);
    text(s, wk, { shape: SH.OVAL, x: 7.05, y: y + 0.3, w: 0.7, h: 0.7, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", fill: { color: C.accent2 }, line: { type: "none" }, objectName: "week " + wk });
    text(s, [{ text: h, options: { bold: true, color: C.text1, breakLine: true } }, { text: t }], { x: 7.95, y: y + 0.12, w: 4.6, h: 1.06, fontSize: 13, valign: "middle" });
  });
  s.addNotes("0:40 · Umair. What works, what is open, and the three gates that check the FYP-2 plan (weeks counted from the first week of FYP-2). Failures at a gate are reported, not removed.");

  // ================= 21. References =================
  s = add("Demo and close");
  head(s, "References", "References");
  const refs = [
    "B. Kerbl, G. Kopanas, T. Leimkühler and G. Drettakis, “3D Gaussian Splatting for real-time radiance field rendering,” ACM Trans. Graphics (SIGGRAPH), vol. 42, no. 4, 2023.",
    "J. L. Schönberger and J.-M. Frahm, “Structure-from-Motion revisited,” in Proc. CVPR, 2016.",
    "L. Pan, D. Baráth, M. Pollefeys and J. L. Schönberger, “Global Structure-from-Motion revisited,” in Proc. ECCV, 2024.",
    "S. Umeyama, “Least-squares estimation of transformation parameters between two point patterns,” IEEE Trans. PAMI, 1991.",
    "M. Tancik et al., “Nerfstudio: a modular framework for neural radiance field development,” in Proc. ACM SIGGRAPH, 2023.",
    "V. Ye et al., “gsplat: an open-source library for Gaussian Splatting,” J. Machine Learning Research, 2025.",
    "H. Lin et al., “Depth Anything 3: recovering the visual space from any views,” arXiv preprint, 2025.",
    "D. Chen et al., “PGSR: planar-based Gaussian Splatting for efficient and high-fidelity surface reconstruction,” 2024.",
    "S. Liu et al., “Grounding DINO: marrying DINO with grounded pre-training for open-set object detection,” in Proc. ECCV, 2024.",
    "A. Kirillov et al., “Segment Anything,” in Proc. ICCV, 2023.",
    "B. Curless and M. Levoy, “A volumetric method for building complex models from range images,” in Proc. SIGGRAPH, 1996.",
    "W. Morgenstern, F. Barthel, A. Hilsmann and P. Eisert, “Compact 3D scene representation via self-organizing Gaussian grids,” in Proc. ECCV, 2024.",
    "Google, “ARCore,” developers.google.com/ar, accessed 2024.",
    "J. Kim, J. Park, D. Shin and Y. M. Kim, “PocketGS: on-device 3D Gaussian Splatting training and rendering,” arXiv preprint, 2025.",
    "Z. Zheng et al., “VIGS-SLAM: visual-inertial Gaussian Splatting SLAM,” arXiv preprint, 2024.",
  ];
  const refRuns = (a, b, n0) => refs.slice(a, b).flatMap((r, i) => [{ text: `[${n0 + i}]  `, options: { bold: true, color: C.accent1 } }, { text: r, options: { breakLine: i < b - a - 1 } }]);
  s.addText(refRuns(0, 8, 1), T({ x: 0.6, y: 1.72, w: 5.9, h: 5.0, fontSize: 13, paraSpaceAfter: 7, objectName: "references 1 to 8" }));
  s.addText(refRuns(8, 15, 9), T({ x: 6.83, y: 1.72, w: 5.9, h: 5.0, fontSize: 13, paraSpaceAfter: 7, objectName: "references 9 to 15" }));
  s.addNotes("Not presented. The full bibliography is in the report.");

  // ================= 22. Thank you =================
  s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Demo and close" });
  pic(s, has("hero_end.jpg") ? "hero_end.jpg" : "hero_site.jpg", 7.333, 0, 6.0, 7.5, "3D model of the classroom in the web viewer");
  s.addImage({ path: im("logo.png"), x: 0.7, y: 0.7, w: 0.95 * logoA, h: 0.95, altText: "BuildScan 3D logo", objectName: "logo" });
  s.addText("Thank you", { placeholder: "title" });
  s.addText("Questions are welcome", { placeholder: "subtitle", bullet: false });
  text(s, [{ text: "Live site  ", options: { color: C.accent5 } }, { text: "build-scan-3d.vercel.app", options: { bold: true, color: C.accent1, hyperlink: { url: "https://build-scan-3d.vercel.app" } } }],
    { x: 0.7, y: 4.35, w: 6.2, h: 0.4, fontSize: 16 });
  text(s, "Muhammad Tayyab  ·  Muhammad Umair  ·  Zaid Fareed\nSupervisor: Mr. Furqan Nasir", { x: 0.7, y: 4.95, w: 6.2, h: 0.75, fontSize: 14, color: C.text2 });
  s.addImage({ path: im("fast.jpg"), x: 0.7, y: 6.32, w: 0.62 * fastA, h: 0.62, altText: "FAST logo", objectName: "FAST logo" });
  text(s, "FAST School of Computing\nNational University of Computer and Emerging Sciences, Islamabad", { x: 0.85 + 0.62 * fastA, y: 6.34, w: 5.6, h: 0.6, fontSize: 11.5, color: C.accent5, valign: "middle" });
  s.addNotes("Questions. Backup slides follow: exit gate, scope changes, team contributions, recordings, the December runs, every featureless-wall step with its score.");

  // ================= Backup =================
  pres.addSection({ title: "Backup" });
  s = pres.addSlide({ masterName: "SECTION", sectionTitle: "Backup" });
  s.addText("BACKUP", { placeholder: "kicker", bullet: false });
  s.addText("Backup slides", { placeholder: "title" });
  s.addText("For questions; not presented.", { placeholder: "body", bullet: false });
  s.addNotes("Not presented. For questions.");

  s = add("Backup");
  head(s, "Backup", "Final-1 exit gate (proposal 11.1)");
  table(s, ["Gate", "Evidence", "Status"], [
    ["(a) A 60 s phone capture uploads and starts the cloud pipeline", "Local automation demonstrated. Upload to the local server works (R-031); server on the new pipeline tested without a GPU; the RunPod mode runs the older recipe; no recorded phone-to-viewer run (TC-31).", statusCell("Partial", "partly")],
    ["(b) ARCore-assisted COLMAP produces a 3DGS scene", "R-134, R-136, R-158", statusCell("Met", "done")],
    ["(c) Scene compressed and rendered in a browser viewer", "Live site with eight published scans; .sog and .spz instead of .ksplat (change C4)", statusCell("Met, format changed", "done")],
    ["(d) Visual-only against ARCore-assisted baseline", "R-141, R-142: both place the same frames (1005 and 409 of 894); path difference 0.6 cm median on the main room (R-194). Reference: the pipeline's own cameras, no external ground truth.", statusCell("Met (internal reference)", "done")],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [3.6, 6.53, 2.0], fontSize: 14, pad: 0.13, name: "exit gate" });
  s.addNotes("Backup. Gate (a) stays partial until the phone-to-viewer run is recorded (FYP-2 gate A).");

  s = add("Backup");
  head(s, "Backup", "Scope and design changes");
  table(s, ["", "Proposal", "Change and reason", "Record"], [
    [{ text: "C1", options: { bold: true, color: C.accent1 } }, "ARCore poses as priors", "SfM poses; ARCore for scale and gravity only (it re-anchors silently, no lens model)", "D-014"],
    [{ text: "C2", options: { bold: true, color: C.accent1 } }, "Redis queue, Node service", "FastAPI server with a GPU lock; one GPU runs one job at a time", "D-034, D-105"],
    [{ text: "C3", options: { bold: true, color: C.accent1 } }, "Materials, MEP, X-ray overlay", "Walls, floor, ceiling, openings and electrical fixtures: the rooms scanned are finished", "D-033"],
    [{ text: "C4", options: { bold: true, color: C.accent1 } }, ".ksplat web files", ".sog: .ksplat is 3.0–3.4 times larger", "D-115, R-164"],
    [{ text: "C5", options: { bold: true, color: C.accent1 } }, "MongoDB review portal", "No database: bundles are files listed by the site; no user accounts", "D-074, D-076"],
    [{ text: "C6", options: { bold: true, color: C.accent1 } }, "Cloud GPU workers in Docker", "Processing on our GPU PCs; RunPod mode kept but not ported", "D-105, OD-7"],
    [{ text: "C7", options: { bold: true, color: C.accent1 } }, "Adaptive splat budget", "Built, off by default (?lod=auto): 33.3 → 16.7 ms; measuring up to 9 cm off", "D-129, R-166"],
    [{ text: "C8", options: { bold: true, color: C.accent1 } }, "15 min for 60 s (NFR3)", "Mid report: 35 min on an RTX 4090; neither measured on a 4090", "D-033"],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [0.6, 3.3, 6.48, 1.75], fontSize: 14, pad: 0.1, name: "change record" });
  s.addNotes("Backup. Recorded in DECISIONS.md. We do not claim a written approval of these changes by the supervisor.");

  s = add("Backup");
  head(s, "Backup", "Team contributions: who answers for what");
  const owns = [
    [ic.phone, "Muhammad Umair", "23I-0662", ["Capture app and upload", "Server and its security", "Online site", "GPU COLMAP build", "Run records", "Layout fix (R-159)"]],
    [ic.cubes, "Muhammad Tayyab", "23I-0636", ["Reconstruction pipeline", "Featureless-wall chain", "Automatic pipeline", "Room layout and semantics", "Mesh", "Viewer lag fix and usability"]],
    [ic.layers, "Zaid Fareed", "23I-0829", ["Compression and the web-export stage", "Measurement markers", "Load-time measurements", "CI/CD and tests", "Poster files"]],
  ];
  owns.forEach(([icon, name, roll, items], i) => {
    const x = 0.6 + i * 4.143;
    card(s, x, 1.72, 3.843, 4.3, "owner card " + name);
    iconCircle(s, icon, x + 0.3, 1.97, 0.7, name);
    text(s, name, { x: x + 1.15, y: 1.98, w: 2.55, h: 0.36, fontSize: 17, bold: true, color: C.text1, valign: "middle" });
    text(s, roll, { x: x + 1.15, y: 2.34, w: 2.55, h: 0.3, fontSize: 12.5, color: C.accent5 });
    bullets(s, items, { x: x + 0.3, y: 2.95, w: 3.3, h: 3.55, fontSize: 15, paraSpaceAfter: 10 });
  });
  caption(s, "Each of us answers questions on our own parts; shared work (viewer, live site, records) is on the Iteration 2 slide.", 0.6, 6.25, 12.13);
  s.addNotes("Backup. Every member must be able to explain their own rows line by line.");

  s = add("Backup");
  head(s, "Backup", "Recordings processed");
  table(s, ["Recording", "Phone", "Length (s)", "Place", "Runs"], [
    ["newRoomAttemptSadness", "realme RMX5111", "240", "Main room (tape sheet)", "R-136, R-139, R-182"],
    ["roomAttemptSadness", "realme RMX5111", "–", "First test room", "R-001"],
    ["roomAttemptSadness2", "realme RMX5111", "–", "Bedroom (mid report)", "R-002, R-004, R-010, R-134"],
    ["scan #1", "Infinix X6833B", "46", "First Linux test", "R-028, R-029"],
    ["scan #2", "Infinix X6833B", "97", "Computer lab with glass", "R-030"],
    ["scan #3", "Infinix X6833B", "185", "Classroom", "R-031"],
    ["scan #5", "Infinix X6833B", "352.5", "Not recorded", "R-229b (branch)"],
    ["scan #6", "Infinix X6833B", "259.8", "L-shaped room", "R-058, R-059, R-158"],
    ["scan #7", "Infinix X6833B", "269.2", "Building under construction", "R-040, R-057, R-226b (branch)"],
    ["scan #8", "Infinix X6833B", "366.5", "Bedroom under construction (drawing)", "R-038, R-039, R-057"],
    ["scan_009", "not recorded", "188", "Featureless walls", "R-145, R-199, R-222b (branch)"],
    ["scan_3028a4de8fa0", "not recorded", "–", "Tiered lecture hall", "R-066, R-067, R-230 (branch)"],
    ["scan #14", "realme RMX5111", "367", "Hall with rows of seats", "R-236 to R-238 (branch)"],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [2.6, 1.9, 1.2, 3.6, 2.83], fontSize: 12, name: "recordings" });
  s.addNotes("Backup. As the report's table of recordings. Runs marked branch are in the run log of feature/robust-capture, after 2 December. A dash: length not recorded.");

  s = add("Backup");
  head(s, "Backup", "Automatic runs on six more recordings (3–5 Dec)");
  table(s, ["Recording, run", "Cameras", "Camera check", "Time", "Scale check", "Layout", "Verdict"], [
    ["scan #7, site, R-226b", "SfM, 1022 of 1023", "35 → 1009 of 1023 (bias fix)", "454.4 min (SfM 326.6, twice)", "−1.45 %, no correction", "closed, 4 walls", "kept"],
    ["scan #8, R-227b", "sensor route", "18 of 1012", "983.2 min stage sum (188 paused)", "−71.8 %, wrong", "not closed", "rejected"],
    ["Lecture hall, R-230", "SfM, 96 % placed", "1045 of 1092", "78.2 min", "unsure (−16 % ± 17 %)", "not closed, 6 walls", "kept; sizes not verified"],
    ["scan #6, L-room, R-228b", "SfM", "1011 of 1013", "SfM 25.8 min; stopped", "–", "–", "stopped (GPU memory)"],
    ["scan #5, R-229b", "SfM", "996 of 999", "model 85.9 min; stopped", "not run", "failed (no walls)", "stopped"],
    ["scan #14, R-238", "SfM without ARCore pairs", "–", "88.4 min (SfM 17.4)", "+32 %, wrong", "closed, 29.9 m²", "inconclusive"],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [2.15, 1.75, 1.95, 2.1, 1.65, 1.35, 1.18], fontSize: 12, name: "december runs" });
  caption(s, "No held-out split in these runs, so no PSNR. Branch run log of feature/robust-capture.", 0.6, 6.4, 12.13);
  s.addNotes("Backup. As the report's table of later runs, failures included. The full-feature comparison run on scan #5 (R-240, 7 December) was stopped in the SfM mapper and gave no model.");

  s = add("Backup");
  head(s, "Backup", "Featureless walls (scan_009): every step, measured");
  table(s, ["Cameras and training", "Held-out PSNR (dB)", "Frames", "Run"], [
    ["Normal SfM", "87 of 5,629 frames placed: no usable model", "–", "R-045"],
    ["Sensor chain with scale-drift correction", "22.67 aligned", "63", "R-094 / R-096"],
    ["+ loop closure with long-range pairs", "23.63 aligned", "63", "R-096"],
    ["+ camera refinement in training", "23.96 aligned", "63", "R-120"],
    ["+ extra video frames in weak stretches", "24.25 aligned, 21.33 fixed cameras", "63", "R-128"],
    ["Automatic pipeline, sensor route chosen by itself", "23.07 aligned (R-128: 24.46)", "61", "R-135"],
    ["Automatic pipeline with ALIKED features", "25.68 aligned (R-128: 24.46); 21.27 fixed (R-128: 21.33)", "61 / 63", "R-145"],
    ["Visual-inertial cameras, made by hand", "22.91 fixed, 25.68 aligned (R-145: 21.02 / 25.44)", "56", "R-193, R-199"],
    ["Visual-inertial stage, pipeline alone", "23.39 fixed, 25.43 aligned; on its own 63: 23.76 / 25.76", "56 / 63", "R-222b (branch)"],
  ], { x: 0.6, y: 1.72, w: 12.13, colW: [4.0, 5.6, 0.85, 1.68], fontSize: 13, pad: 0.07, name: "featureless steps" });
  caption(s, "\"Fixed\": test cameras as solved; \"aligned\": each test camera moved to its best fit first, which hides misplaced cameras. Rows with different frame sets are not a paired comparison.",
    0.6, 6.25, 12.13, 0.5);
  s.addNotes("Backup. The report's table of the featureless walls, plus R-222b from the branch run log (its 56-frame values computed on 8 December from its per-frame results). Compare only rows with the same frame count, or the values given in brackets, which are on the same frames.");

  await pres.writeFile({ fileName: OUT });
  if (APPLY) await require(APPLY).applyTheme(OUT, THEME);
  else await writeThemeColors(OUT, THEME);
  console.log("wrote", OUT);
}
main().catch((e) => { console.error(e); process.exit(1); });
