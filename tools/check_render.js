// Renders every dashboard view with the local data files, the same way the public page does.
// Exit code 1 if any view throws. Run before every push: node tools/check_render.js
const fs = require("fs"), path = require("path"), vm = require("vm");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/)[1];
const els = {};
const document = { getElementById: id => (els[id] = els[id] || { innerHTML: "", textContent: "" }) };
const read = f => fs.readFileSync(path.join(root, "data", f), "utf8");
const res = f => { const p = path.join(root, "data", f); const ok = fs.existsSync(p);
  return Promise.resolve({ ok, json: () => Promise.resolve(JSON.parse(read(f))), text: () => Promise.resolve(ok ? read(f) : "") }); };
const ctx = { document, window: { addEventListener() {} }, location: { hash: "" }, fetch: u => res(u.replace("data/", "")), console, Promise, Date, Math, JSON, String, Number, Object, Map, Set };
vm.createContext(ctx);
vm.runInContext(script.replace(/\.catch\(e => \{ document[\s\S]*?\}\);\s*$/, ";"), ctx);
setTimeout(() => {
  const errs = [];
  const views = [["ops"], ["check"], ["plan"], ["exp"], ["perf", "all"], ...JSON.parse(read("accounts.json")).map(a => ["perf", a.id])];
  for (const [v, s] of views) {
    try { vm.runInContext(`go(${JSON.stringify(v)}, ${JSON.stringify(s)})`, ctx);
      if (!els.view.innerHTML.length) errs.push(`${v}/${s}: empty`); }
    catch (e) { errs.push(`${v}/${s}: ${e.message}`); }
  }
  if (!els.kpis || !els.kpis.innerHTML) errs.push("kpis: empty");
  if (JSON.parse(read("notes.json")).reset && !(els.money && els.money.innerHTML.includes("수익화"))) errs.push("money: empty");
  // 12/20: two problems shared ids p8/p9 and an update landed on the wrong one.
  const ids = JSON.parse(read("notes.json")).problems.map(p => p.id);
  const dup = ids.filter((id, i) => ids.indexOf(id) !== i);
  if (dup.length) errs.push("problems: duplicate id " + dup.join(","));
  if (errs.length) { console.log("RENDER FAIL\n" + errs.join("\n")); process.exit(1); }
  if (process.env.SHOW) console.log(els.kpis.innerHTML.replace(/<[^>]+>/g, " ").replace(/\s+/g, " "));
  console.log(`RENDER OK ${views.length} views, kpis ${els.kpis.innerHTML.length} chars`);
}, 200);
