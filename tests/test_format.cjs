const assert = require("node:assert/strict");
const { renderBold } = require("../static/format.js");
const document = { createElement: tag => ({tag, textContent: ""}), createTextNode: text => ({text}) };
function run(str) {
  const target = {ownerDocument: document, children: [], append(node) { this.children.push(node); }};
  renderBold(target, str);
  return target.children;
}
assert.deepEqual(run("Count **4**."), [{text:"Count "},{tag:"strong",textContent:"4"},{text:"."}]);
assert.deepEqual(run("**<img src=x onerror=alert(1)>**"), [{tag:"strong",textContent:"<img src=x onerror=alert(1)>"}]);
assert.deepEqual(run("unfinished **bold"), [{text:"unfinished **bold"}]);
assert.deepEqual(run("<script>alert(1)</script>"), [{text:"<script>alert(1)</script>"}]);
console.log("4 formatting assertions passed");
