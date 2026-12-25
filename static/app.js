"use strict";
const $ = (id) => document.getElementById(id);
let session = localStorage.getItem("lead-session") || crypto.randomUUID();
localStorage.setItem("lead-session", session);
let busy = false;
const messages = $("messages");
const welcome = $("welcome");
function bubble(role, content, tools = [], error = false) {
  welcome.hidden = true;
  const box = document.createElement("article");
  box.className = "message " + role + (error ? " error" : "");
  const label = document.createElement("div"); label.className = "label";
  label.textContent = role === "user" ? "אתם" : "Lead Copilot";
  const text = document.createElement("div"); text.dir = "auto";
  if (role === "assistant" && !error) renderBold(text, content);
  else text.textContent = content;
  box.append(label,text);
  if (tools.length) {
    const list = document.createElement("div"); list.className = "tools";
    for (const event of tools) {
      const chip = document.createElement("span"); chip.className = "tool";
      chip.textContent = event.name + (event.error ? " · error" : " ✓");
      list.append(chip);
    }
    box.append(list);
  }
  messages.append(box); messages.scrollTop = messages.scrollHeight; return box;
}
async function status() {
  try {
    const r = await fetch("/api/status"); if (!r.ok) throw Error();
    const s = await r.json(); $("mode").textContent = s.mode === "live" ? "Claude · מודל חי" : "הדגמה · ללא LLM";
    $("mode").classList.toggle("live", s.mode === "live");
    $("total").textContent = s.data.total; $("dates").textContent = s.data.first + " — " + s.data.last;
    $("hint").textContent = s.mode === "live" ? "מודל Claude משתמש בכלים לקריאת נתוני דמה." : "מצב הדגמה מוגבל; לא מתבצעת פנייה למודל AI.";
  } catch { $("mode").textContent = "לא זמין"; }
}
async function history() {
  try {
    const r = await fetch("/api/history?session="+encodeURIComponent(session)); if (!r.ok) return;
    const d = await r.json(); d.messages.forEach(m => bubble(m.role,m.content));
  } catch {}
}
async function send(q) {
  if (busy || !q.trim()) return;
  busy = true; $("send").disabled = true; $("new-chat").disabled = true; $("question").value = "";
  bubble("user",q); const waiting = bubble("assistant","בודק את הנתונים…");
  try {
    const response = await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({session,message:q})});
    const result = await response.json(); waiting.remove();
    if (!response.ok) bubble("assistant",result.error || "אירעה שגיאה",[],true);
    else bubble("assistant", result.answer, result.tools);
  } catch { waiting.remove(); bubble("assistant","לא ניתן להתחבר לשרת המקומי.",[],true); }
  finally { busy=false; $("send").disabled=false; $("new-chat").disabled=false; $("question").focus(); }
}
$("chat-form").addEventListener("submit",e=>{e.preventDefault();send($("question").value);});
$("question").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send($("question").value);}});
document.querySelectorAll("[data-q]").forEach(b=>b.addEventListener("click",()=>send(b.dataset.q)));
$("new-chat").addEventListener("click",()=>{if(busy)return;session=crypto.randomUUID();localStorage.setItem("lead-session",session);messages.querySelectorAll(".message").forEach(x=>x.remove());welcome.hidden=false;$("question").focus();});
status();history();
