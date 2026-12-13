const Topo = (() => {
  let cy, tid, mode = "select", linkSrc = null, counter = 1;

  async function init() {
    tid = localStorage.getItem("currentTopology");
    if (!tid) {
      const r = await API.post("/api/topology/new", { name: "New" });
      tid = r.id;
      localStorage.setItem("currentTopology", tid);
    }
    cy = cytoscape({
      container: document.getElementById("cy"),
      elements: [],
      style: [
        { selector: "node[type='router']", style: {
          "background-color": "#3b82f6", label: "data(label)", color: "#fff",
          "font-size": 11, "text-valign": "center", width: 48, height: 48 } },
        { selector: "node[type='network']", style: {
          "background-color": "#64748b", shape: "round-rectangle",
          label: "data(label)", color: "#fff", "font-size": 9,
          width: 70, height: 28 } },
        { selector: "edge", style: {
          "line-color": "#475569", width: 3, label: "data(label)",
          "font-size": 8, color: "#94a3b8", "target-arrow-shape": "none" } },
        { selector: "edge[status='down']", style: {
          "line-color": "#ef4444", "line-style": "dashed" } },
        { selector: ":selected", style: {
          "border-width": 3, "border-color": "#fbbf24" } },
      ],
      layout: { name: "grid" },
    });
    cy.on("tap", "node", evt => onNodeTap(evt.target));
    cy.on("tap", "edge", evt => onEdgeTap(evt.target));
    await refresh();
  }

  async function onNodeTap(node) {
    if (mode === "delete") {
      if (node.data("type") === "router") {
        await API.del(`/api/topology/${tid}/router/${node.id()}`);
        node.remove();
        toast("Router removed");
      }
      return;
    }
    if (mode === "link") {
      if (!linkSrc) {
        linkSrc = node.id();
        toast(`Source: ${linkSrc}. Tap target router.`);
        return;
      }
      if (linkSrc === node.id()) { linkSrc = null; return; }
      const src = linkSrc; linkSrc = null;
      const srcNode = cy.getElementById(src);
      const used = n => new Set(
        n.connectedEdges().map(e =>
          e.data("source") === n.id() ? e.data("a_iface") : e.data("b_iface"))
      );
      const pick = usedSet => ["G0/0","G0/1","G0/2","G0/3"]
        .find(n => !usedSet.has(n)) || "G0/9";
      const a_iface = pick(used(srcNode));
      const b_iface = pick(used(node));
      const id = `L${Date.now()}`;
      try {
        await API.post(`/api/topology/${tid}/link`, {
          id, a: src, b: node.id(), a_iface, b_iface, cost: 1, delay: 10,
        });
        cy.add({ data: { id, source: src, target: node.id(),
                         label: "1", status: "up",
                         a_iface, b_iface } });
        toast(`Link ${src}↔${node.id()} (${a_iface}/${b_iface})`);
      } catch (e) { toast(e.message, "danger"); }
      return;
    }
    renderInspector(node.data());
  }

  function onEdgeTap(edge) {
    if (mode === "delete") { edge.remove(); return; }
    renderInspector({ ...edge.data(), _kind: "edge" });
  }

  function renderInspector(data) {
    document.getElementById("inspector").innerHTML =
      `<div class="mono text-xs space-y-1">` +
      Object.entries(data).map(([k, v]) =>
        `<div><span class="text-slate-500">${k}:</span> ${v}</div>`).join("") +
      `</div>`;
  }

  async function addRouter() {
    const id = `R${counter++}`;
    try {
      await API.post(`/api/topology/${tid}/router`, { id, hostname: id });
      cy.add({ data: { id, label: id, type: "router" } });
      cy.layout({ name: "grid" }).run();
      toast(`Router ${id} added`);
    } catch (e) { toast(e.message, "danger"); }
  }

  function linkMode()  { mode = "link";   linkSrc = null; toast("Link mode: click two routers"); }
  function deleteMode() { mode = "delete"; toast("Delete mode: click a node/edge"); }
  function zoom(f)      { cy.zoom(cy.zoom() * f); }

  async function loadExample() {
    const ips = {
      R1: { "G0/0": "10.0.12.1", "G0/1": "10.0.13.1" },
      R2: { "G0/0": "10.0.12.2", "G0/1": "10.0.23.2" },
      R3: { "G0/0": "10.0.13.3", "G0/1": "10.0.23.3" },
    };
    for (const [r, ifaces] of Object.entries(ips)) {
      await API.post(`/api/topology/${tid}/router`, { id: r, hostname: r });
      for (const [n, ip] of Object.entries(ifaces)) {
        await API.post(`/api/topology/${tid}/interface`, {
          router: r, name: n, ip, mask: "255.255.255.0", cost: 10,
        });
      }
    }
    const links = [
      { id: "L12", a: "R1", b: "R2", a_iface: "G0/0", b_iface: "G0/0", cost: 10 },
      { id: "L23", a: "R2", b: "R3", a_iface: "G0/1", b_iface: "G0/1", cost: 10 },
      { id: "L13", a: "R1", b: "R3", a_iface: "G0/1", b_iface: "G0/0", cost: 10 },
    ];
    for (const l of links) await API.post(`/api/topology/${tid}/link`, l);
    await refresh();
    toast("Example topology loaded");
  }

  async function save() { toast("Topology persisted in session"); }

  async function refresh() {
    const snap = await API.get(`/api/topology/${tid}`);
    cy.elements().remove();
    snap.routers.forEach(r =>
      cy.add({ data: { id: r.id, label: r.hostname, type: "router" } }));
    snap.links.forEach(l =>
      cy.add({ data: { id: l.id, source: l.a, target: l.b,
                       label: String(l.cost), status: l.status,
                       a_iface: l.a_iface, b_iface: l.b_iface } }));
    cy.layout({ name: "cose", animate: false }).run();
  }

  function toast(msg, kind = "success") {
    const t = document.createElement("div");
    t.className = `toast bg-${kind === "danger" ? "red" : "emerald"}-600 text-white`;
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 2500);
  }

  return { init, addRouter, linkMode, deleteMode, zoom,
           loadExample, save, refresh, getCy: () => cy, getTid: () => tid };
})();
document.addEventListener("DOMContentLoaded", Topo.init);