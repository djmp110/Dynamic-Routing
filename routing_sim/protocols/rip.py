"""
RIP (RFC 2453) — simplified educational implementation.
- Distance-vector, hop count metric (max 15, 16 = infinity)
- Bellman-Ford iteration to convergence
- Split horizon + route poisoning
"""
from .base import RoutingProtocol
from ..models.topology import Topology
from ..models.routing_table import RouteEntry

MAX_METRIC = 16

class RIP(RoutingProtocol):
    name = "RIP"

    def __init__(self, split_horizon: bool = True):
        self.split_horizon = split_horizon

    def run(self, topology: Topology) -> dict:
        self._broadcast_connected(topology)

        # Each router advertises {network_key: (metric, iface)}
        adv: dict[str, dict] = {}
        for rid, r in topology.routers.items():
            if r.status != "up":
                continue
            ad = {}
            for (dest, mask), e in r.table.entries.items():
                if e.protocol == "Connected":
                    ad[(dest, mask)] = (0, e.out_interface)
            adv[rid] = ad

        # Bellman-Ford to convergence
        for _ in range(len(topology.routers) + 1):
            changed = False
            for rid, r in topology.routers.items():
                if r.status != "up":
                    continue
                for nbr_id, iface, cost, _delay in topology.router_neighbors(rid):
                    nbr = topology.routers.get(nbr_id)
                    if not nbr or nbr.status != "up":
                        continue
                    for (dest, mask), (nmetric, niface) in adv.get(nbr_id, {}).items():
                        # Split horizon: don't advertise back out the iface we learned from
                        if self.split_horizon and niface == iface:
                            continue
                        new_metric = min(nmetric + 1, MAX_METRIC)
                        if new_metric >= MAX_METRIC:
                            continue
                        key = (dest, mask)
                        cur = adv[rid].get(key)
                        if cur is None or new_metric < cur[0]:
                            adv[rid][key] = (new_metric, iface)
                            changed = True
            if not changed:
                break

        # Install routes
        for rid, r in topology.routers.items():
            for (dest, mask), (metric, iface) in adv.get(rid, {}).items():
                if metric == 0:
                    continue   # connected handled already
                # find next-hop IP: neighbor on iface
                nbr_ip = self._next_hop_ip(topology, rid, iface)
                r.table.add(RouteEntry(
                    destination=dest, mask=mask, next_hop=nbr_ip,
                    out_interface=iface, metric=metric, protocol="RIP"
                ))
        return self._snapshot(topology)

    def _next_hop_ip(self, topo: Topology, rid: str, iface_name: str) -> str:
        for l in topo.links.values():
            if l.a == rid and l.a_iface == iface_name:
                nbr = topo.routers.get(l.b)
                if nbr and l.b_iface in nbr.interfaces:
                    return nbr.interfaces[l.b_iface].ip
        return "0.0.0.0"

    def _snapshot(self, topo: Topology) -> dict:
        return {rid: [e.to_dict() for e in r.table.entries.values()
                      if e.protocol == "RIP"]
                for rid, r in topo.routers.items()}