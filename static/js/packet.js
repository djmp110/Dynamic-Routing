let cyP;
(async function initPacket() {
  const tid = localStorage.getItem("currentTopology");
  if (!tid) return;
  const snap = await API.get(`/api/topology/${tid}`);
  cyP = cytoscape({
    container: document.getElementById("cyPacket"),
    elements: [
      ...snap.routers.map(r => ({ data: { id: r.id, label: r.hostname } })),
      ...snap.links.map(l => ({ data: { id: l.id, source: l.a, target: l.b } })),
    ],
    style: [
      { selector: "node", style: { "background-color": "#3b82f6", label: "data(label)",
        color: "#fff", "font-size": 10, "text-valign": "center" } },
      { selector: "edge", style: { "line-color": "#475569", width: 2 } },
      { selector: ".active", style: { "line-color": "#10b981", width: 5 } },
    ],
    layout: { name: "cose", animate: false },
  });
})();

async function sendPkt() {
  if (!cyP) return;
  const tid = localStorage.getItem("currentTopology");
  const src = document.getElementById("srcIp").value.trim();
  const dst = document.getElementById("dstIp").value.trim();
  cyP.edges().removeClass("active");
  try {
    const r = await API.post(`/api/packet/${tid}/send`, { src, dst });
    const log = document.getElementById("hopLog");
    if (!r.success) {
      log.innerHTML = `<div class="text-red-400">✗ ${r.reason}</div>`;
      return;
    }
    log.innerHTML = r.hops.map((h, i) => `
      <div>Hop ${i + 1}: <b>${h.router_hostname}</b>
        ${h.next_hop ? `→ ${h.next_hop} via ${h.out_interface} (${h.protocol})`
                     : " ✓ destination"}</div>`).join("");
    for (let i = 0; i < r.hops.length - 1; i++) {
      const a = r.hops[i].router, b = r.hops[i + 1].router;
      cyP.edges(`[source="${a}"][target="${b}"], [source="${b}"][target="${a}"]`)
         .addClass("active");
      await new Promise(res => setTimeout(res, 350));
    }
  } catch (e) { alert(e.message); }
}