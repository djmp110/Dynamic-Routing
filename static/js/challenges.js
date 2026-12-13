(async function challenges() {
  const tid = localStorage.getItem("currentTopology");
  const list = await API.get("/api/learning/challenges");
  const wrap = document.getElementById("challengeList");

  wrap.innerHTML = list.map(c => `
    <div class="card" id="ch-${c.id}">
      <h3 class="font-bold">${c.title}</h3>
      <p class="text-xs text-slate-400 mt-1">${c.objective}</p>
      <details class="mt-3 text-sm">
        <summary class="cursor-pointer">Hint</summary>
        <p class="mt-2 text-slate-400">${c.hint}</p>
      </details>
      <button class="btn btn-primary mt-3" onclick="verify('${c.id}')">
        Verify my topology</button>
      <div id="result-${c.id}" class="mt-3 text-sm"></div>
    </div>
  `).join("");
})();

async function verify(challengeId) {
  const tid = localStorage.getItem("currentTopology");
  if (!tid) return alert("Open the Topology Builder first.");
  const box = document.getElementById(`result-${challengeId}`);
  box.innerHTML = '<span class="text-slate-400">Checking…</span>';
  try {
    const r = await API.post("/api/learning/verify",
                             { topology: tid, challenge: challengeId });
    box.innerHTML = r.checks.map(c =>
      `<div class="${c.passed ? "text-emerald-400" : "text-red-400"}">
        ${c.passed ? "✓" : "✗"} ${c.name}
        ${c.detail ? `<span class="text-slate-500">— ${c.detail}</span>` : ""}
      </div>`).join("") +
      (r.passed
        ? '<div class="mt-2 text-emerald-400 font-bold">🎉 Challenge complete!</div>'
        : '<div class="mt-2 text-amber-400">Keep working — check the hints above.</div>');
  } catch (e) {
    box.innerHTML = `<span class="text-red-400">${e.message}</span>`;
  }
}