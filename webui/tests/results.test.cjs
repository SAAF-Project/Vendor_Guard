const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const opening = html.indexOf("  function showResults(ev) {");
const closing = html.indexOf("  function countUp(", opening);
assert.ok(opening >= 0 && closing > opening, "Locate the actual results renderer");
const renderer = new vm.Script(html.slice(opening, closing) + "\nshowResults({t: 1000});");

function element() {
  return {
    children: [],
    style: {},
    classList: {remove() {}},
    scrollIntoView() {},
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = children; }
  };
}

function render(scorecard) {
  const elements = new Map();
  const select = (name) => {
    if (!elements.has(name)) elements.set(name, element());
    return elements.get(name);
  };
  renderer.runInNewContext({
    state: {scorecard: {scorecard, findings: 1}, runId: "synthetic-run"},
    document: {createElement: element},
    $: select,
    fmt: () => "1s",
    countUp: () => {},
    TOKEN: "synthetic-token",
    REDUCED: true
  });
  return Object.fromEntries(elements);
}

test("explicitly unassessed controls stay visible in the badge, count and table", () => {
  const ui = render({DORA: {rag: "Not Assessed", total: 1, not_assessed: 1}});
  assert.equal(ui.shield.textContent, "NOT ASSESSED");
  assert.match(ui["verdict-sub"].textContent, /1 explicitly not assessed/);
  assert.equal(ui["score-body"].children[0].children.at(-1).textContent, 1);
});

test("red and amber stay visible alongside unassessed controls", () => {
  for (const severity of ["Red", "Amber"]) {
    const ui = render({
      DORA: {rag: "Not Assessed", not_assessed: 1},
      ISO: {rag: severity, gaps: 1}
    });
    assert.equal(ui.shield.textContent, severity.toUpperCase());
    assert.match(ui["verdict-sub"].textContent, /1 explicitly not assessed/);
  }
});

test("empty or unknown results never turn green", () => {
  for (const scorecard of [{}, {DORA: {rag: "Unavailable"}}]) {
    assert.equal(render(scorecard).shield.className, "shield Unassessed");
  }
});

test("an explicitly green result stays green", () => {
  assert.equal(render({DORA: {rag: "Green"}}).shield.textContent, "GREEN");
});
