/* Stateless MarketMind AI chat UI. No login, cookies or browser persistence. */
(() => {
  const form = document.getElementById("chat");
  const input = document.getElementById("question");
  if (!form || !input) return;

  const apiBase = (() => {
    const configured = document.querySelector('meta[name="marketmind-api-base"]')?.content?.trim();
    if (configured) return configured.replace(/\/$/, "");
    const host = location.hostname;
    if (host.endsWith(".app.github.dev") && /-5500\./.test(host)) {
      return location.protocol + "//" + host.replace("-5500.", "-8000.");
    }
    return "http://127.0.0.1:8000";
  })();

  const panel = form.closest(".chat");
  const history = document.createElement("div");
  history.id = "mm-chat-history";
  history.setAttribute("aria-live", "polite");
  history.style.cssText = "max-height:260px;overflow:auto;margin-top:10px;font-size:10px;line-height:1.55";
  panel.insertBefore(history, form);

  const market = () => document.getElementById("mm-market")?.value || "US";
  const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, c => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  }[c]));

  function append(role, text, sources = []) {
    const item = document.createElement("div");
    item.style.cssText = "padding:9px 0;border-top:1px solid #293541;white-space:pre-wrap;overflow-wrap:anywhere";
    const label = role === "user" ? "YOU" : "MARKETMIND AI";
    const links = sources.length ? '<div style="margin-top:7px;color:#91a0ae">Sources</div>' + sources.map((source, i) => {
      const label = escapeHtml(source.title || source.publisher || ("Source " + (i + 1)));
      const date = source.published_at ? " · " + escapeHtml(source.published_at) : "";
      return source.url
        ? '<div><a href="' + escapeHtml(source.url) + '" target="_blank" rel="noopener noreferrer" style="color:#8bb8ff">' + (i + 1) + ". " + label + '</a><small style="color:#82909e">' + date + '</small></div>'
        : '<div style="color:#aab6c2">' + (i + 1) + ". " + label + " · internal guide</div>";
    }).join("") : "";
    item.innerHTML = '<b style="color:' + (role === "user" ? "#9dbdf0" : "#75d6b0") + '">' + label + '</b><div style="margin-top:4px">' + escapeHtml(text) + '</div>' + links;
    history.appendChild(item);
    history.scrollTop = history.scrollHeight;
  }

  form.onsubmit = async event => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return;
    append("user", message);
    input.value = "";
    const submit = form.querySelector("button");
    if (submit) submit.disabled = true;
    const pending = document.createElement("div");
    pending.textContent = "Searching research context and preparing an answer…";
    pending.style.cssText = "padding:8px 0;color:#91a0ae";
    history.appendChild(pending);
    try {
      const response = await fetch(apiBase + "/api/chat", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({message, market: market()})
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body?.detail?.message || body?.detail || ("API error " + response.status));
      pending.remove();
      append("assistant", body.answer, body.sources || []);
      if (body.retrieval_warnings?.length) append("assistant", "Note: " + body.retrieval_warnings.join(" "));
    } catch (error) {
      pending.remove();
      append("assistant", "I couldn't complete that request: " + error.message);
    } finally {
      if (submit) submit.disabled = false;
    }
  };
})();
