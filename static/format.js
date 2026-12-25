"use strict";
// Only paired **bold** is interpreted; all other content is literal text.
function renderBold(target, content) {
  const parts = String(content).split(/(\*\*[^*\r\n]+\*\*)/g);
  for (const part of parts) {
    if (!part) continue;
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4 && !part.slice(2,-2).includes("*")) {
      const strong = target.ownerDocument.createElement("strong");
      strong.textContent = part.slice(2,-2);
      target.append(strong);
    } else target.append(target.ownerDocument.createTextNode(part));
  }
}
if (typeof module !== "undefined" && module.exports) module.exports = { renderBold };
