const fs = require("fs");
const path = require("path");

const DECRESS_DIR = path.join(__dirname, "decress_thai");

function countModCharacters(modPath) {
  const enPath = path.join(modPath, "lang", "en_us.json");
  const thPath = path.join(modPath, "lang", "th_th.json");

  const result = { enChars: 0, enKeys: 0, thChars: 0, thKeys: 0, untranslatedChars: 0, untranslatedKeys: 0 };

  let enData = {};
  let thData = {};

  if (fs.existsSync(enPath)) {
    try {
      const raw = fs.readFileSync(enPath, "utf-8").replace(/[\x00-\x1f\x7f]/g, m => m === '\n' || m === '\r' || m === '\t' ? m : '');
      enData = JSON.parse(raw);
      const values = Object.values(enData);
      result.enChars = values.reduce((sum, v) => sum + String(v).length, 0);
      result.enKeys = values.length;
    } catch (e) {
      console.error(`  Warning: Could not parse ${enPath}: ${e.message}`);
    }
  }

  if (fs.existsSync(thPath)) {
    try {
      const raw = fs.readFileSync(thPath, "utf-8").replace(/[\x00-\x1f\x7f]/g, m => m === '\n' || m === '\r' || m === '\t' ? m : '');
      thData = JSON.parse(raw);
      const values = Object.values(thData);
      result.thChars = values.reduce((sum, v) => sum + String(v).length, 0);
      result.thKeys = values.length;
    } catch (e) {
      console.error(`  Warning: Could not parse ${thPath}: ${e.message}`);
    }
  }

  if (Object.keys(enData).length > 0 && Object.keys(thData).length > 0) {
    for (const [key, value] of Object.entries(enData)) {
      if (!(key in thData)) {
        result.untranslatedChars += String(value).length;
        result.untranslatedKeys += 1;
      }
    }
  } else if (Object.keys(enData).length > 0) {
    result.untranslatedChars = result.enChars;
    result.untranslatedKeys = result.enKeys;
  }

  return result;
}

function fmt(n) {
  return n.toLocaleString("en-US");
}

function pad(s, w, right = false) {
  const str = String(s);
  return right ? str.padStart(w) : str.padEnd(w);
}

const mods = fs.readdirSync(DECRESS_DIR)
  .filter(name => fs.statSync(path.join(DECRESS_DIR, name)).isDirectory())
  .sort();

let totalEn = 0, totalTh = 0, totalUn = 0;
let totalEnKeys = 0, totalThKeys = 0, totalUnKeys = 0;
const rows = [];

for (const mod of mods) {
  const r = countModCharacters(path.join(DECRESS_DIR, mod));
  totalEn += r.enChars;
  totalTh += r.thChars;
  totalUn += r.untranslatedChars;
  totalEnKeys += r.enKeys;
  totalThKeys += r.thKeys;
  totalUnKeys += r.untranslatedKeys;
  rows.push({ mod, ...r });
}

console.log("=".repeat(80));
console.log("MINECRAFT MOD TRANSLATION CHARACTER COUNT");
console.log("=".repeat(80));
console.log();
console.log(`${pad("Mod", 40)} ${pad("EN chars", 10, true)} ${pad("TH chars", 10, true)} ${pad("Untranslated", 12, true)} ${pad("Keys", 6, true)}`);
console.log("-".repeat(80));

for (const r of rows) {
  console.log(`${pad(r.mod.slice(0, 38), 40)} ${pad(fmt(r.enChars), 10, true)} ${pad(fmt(r.thChars), 10, true)} ${pad(fmt(r.untranslatedChars), 12, true)} ${pad(fmt(r.enKeys), 6, true)}`);
}

console.log("-".repeat(80));
console.log(`${pad("TOTAL", 40)} ${pad(fmt(totalEn), 10, true)} ${pad(fmt(totalTh), 10, true)} ${pad(fmt(totalUn), 12, true)} ${pad(fmt(totalEnKeys), 6, true)}`);
console.log();
console.log("=".repeat(80));
console.log("SUMMARY");
console.log("=".repeat(80));
console.log(`  Total mods:                ${pad(fmt(mods.length), 10, true)}`);
console.log(`  Total EN characters:       ${pad(fmt(totalEn), 10, true)}`);
console.log(`  Total TH characters:       ${pad(fmt(totalTh), 10, true)}`);
console.log(`  Untranslated characters:   ${pad(fmt(totalUn), 10, true)}`);
console.log(`  Total EN keys:             ${pad(fmt(totalEnKeys), 10, true)}`);
console.log(`  Total TH keys:             ${pad(fmt(totalThKeys), 10, true)}`);
console.log(`  Untranslated keys:         ${pad(fmt(totalUnKeys), 10, true)}`);
const coverage = totalEnKeys > 0 ? (totalThKeys / totalEnKeys * 100).toFixed(1) : "0.0";
console.log(`  Translation coverage:      ${pad(coverage + "%", 10, true)}`);
console.log();

if (totalUn > 0) {
  console.log("=".repeat(80));
  console.log("API COST ESTIMATES (for untranslated text)");
  console.log("=".repeat(80));
  console.log(`  Characters to translate:   ${pad(fmt(totalUn), 10, true)}`);
  console.log();
  console.log(`  DeepL API Free:            500,000 chars/month free`);
  console.log(`  DeepL API Pro:             $20/month + $25 per 1M chars`);
  console.log(`    Estimated cost:          $${(totalUn / 1_000_000 * 25).toFixed(2)}`);
  console.log();
  console.log(`  Google Translate API:      500,000 chars/month free`);
  console.log(`    Then $20 per 1M chars`);
  console.log(`    Estimated cost:          $${(totalUn / 1_000_000 * 20).toFixed(2)}`);
  console.log();
  const tokensApprox = Math.round(totalUn / 4);
  console.log(`  Claude API (estimate):     ~${fmt(tokensApprox)} input tokens`);
  console.log(`    Claude Haiku:            $${(tokensApprox / 1_000_000 * 1).toFixed(2)} (input) + output`);
  console.log(`    Claude Sonnet:           $${(tokensApprox / 1_000_000 * 3).toFixed(2)} (input) + output`);
}
