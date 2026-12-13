"""
EIGRP (simplified DUAL) — hybrid distance-vector.
- Composite metric from bandwidth & delay: 256 * (10^7/min_bw + Σdelay)
- Neighbor discovery, reported distance, feasible distance
- DUAL: successor + feasible successor selection
"""
from .base import RoutingProtocol
from ..models.topology import Topology
from ..models.routing_table import RouteEntry

class EIGRP(RoutingProtocol):
    name = "EIGRP"

    def run(self, topology: Topology) -> dict:
        self._broadcast_connected(topology)
        # For each router, gather advertised routes from each neighbor, then DUAL pick
        for rid, r in topology.routers.items():
            if r.status != "up":
                continue
            candidates = {}   # (dest, mask) -> list of (rd, metric, iface, nbr_ip, nbr_rid)
            for nbr_id, iface, cost, delay in topology.router_neighbors(rid):
                nbr = topology.routers.get(nbr_id)
                if not nbr or nbr.status != "up":
                    continue
                nbr_iface_ip = self._iface_ip(topology, nbr_id, rid)
                for (dest, mask), e in nbr.table.entries.items():
                    if e.protocol not in ("Connected", "EIGRP"):
                        continue
                    # Reported distance = neighbor's metric to dest
                    rd = e.metric
                    # Our distance to neighbor + rd
                    composite = 256 * (10_000_000 // max(cost, 1) + delay + rd // 256)
                    candidates.setdefault((dest, mask), []).append(
                        (rd, composite, iface, nbr_iface_ip, nbr_id)
                    )

            # DUAL: pick lowest composite = successor; keep feasible successors
            for key, cands in candidates.items():
                cands.sort(key=lambda x: x[1])
                rd_s, best_metric, iface, nbr_ip, _ = cands[0]
                # Feasibility condition: RD < FD
                feasible = [c for c in cands[1:] if c[0] < best_metric]
                dest, mask = key
                r.table.add(RouteEntry(
                    destination=dest, mask=mask,
                    next_hop=nbr_ip, out_interface=iface,
                    metric=best_metric, protocol="EIGRP"
                ))
                # (feasible successors stored on router for teaching — optional)
        return {rid: [e.to_dict() for e in r.table.entries.values()
                      if e.protocol == "EIGRP"]
                for rid, r in topology.routers.items()}

    def _iface_ip(self, topo, owner, other):
        for l in topo.links.values():
            if l.a == owner and l.b == other:
                r = topo.routers.get(owner)
                return r.interfaces[l.a_iface].ip if r and l.a_iface in r.interfaces else "0.0.0.0"
            if l.b == owner and l.a == other:
                r = topo.routers.get(owner)
                return r.interfaces[l.b_iface].ip if r and l.b_iface in r.interfaces else "0.0.0.0"
        return "0.0.0.0"