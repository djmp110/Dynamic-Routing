(async function dashboard() {
  const tid = localStorage.getItem("currentTopology");
  const el = id => document.getElementById(id);
  if (!tid) return;
  try {
    const snap = await API.get(`/api/topology/${tid}`);
    el("routerCount").textContent = snap.routers.length;
    el("networkCount").textContent = snap.networks.length;
    const protos = new Set();
    let learned = 0;
    snap.routers.forEach(r => r.table.forEach(e => {
      if (e.protocol !== "Connected") { protos.add(e.protocol); learned++; }
    }));
    el("activeProtocol").textContent = [...protos].join(", ") || "—";
    el("routeCount").textContent = learned;

    const cy = cytoscape({
      container: el("miniTopology"),
      elements: [
        ...snap.routers.map(r => ({ data: { id: r.id, label: r.hostname } })),
        ...snap.links.map(l => ({ data: { id: l.id, source: l.a, target: l.b } })),
      ],
      style: [
        { selector: "node", style: { "background-color": "#3b82f6", label: "data(label)",
          color: "#e2e8f0", "font-size": 10, "text-valign": "center", "text-halign": "center" } },
        { selector: "edge", style: { "line-color": "#475569", width: 2 } },
      ],
      layout: { name: "cose", animate: false },
    });
  } catch (e) { console.warn(e); }
})();