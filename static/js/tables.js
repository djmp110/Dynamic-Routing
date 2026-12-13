(async function tables() {
  const tid = localStorage.getItem("currentTopology");
  if (!tid) return;
  const snap = await API.get(`/api/topology/${tid}`);
  const tabs = document.getElementById("routerTabs");
  const body = document.getElementById("tableBody");

  function render(router) {
    body.innerHTML = router.table.map(e => `
      <tr class="border-t border-slate-700">
        <td class="p-2"><span class="route-code code-${e.code}">${e.code}</span></td>
        <td>${e.destination}</td><td>${e.mask}</td>
        <td>${e.next_hop}</td><td>${e.out_interface}</td>
        <td>${e.metric}</td><td>${e.protocol}</td>
        <td>${e.status}</td>
      </tr>`).join("");
  }

  snap.routers.forEach((r, i) => {
    const b = document.createElement("button");
    b.className = "btn btn-ghost";
    b.textContent = r.hostname;
    b.onclick = () => render(r);
    tabs.appendChild(b);
    if (i === 0) render(r);
  });
})();