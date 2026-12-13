"""
OSPF (simplified) — link-state, Dijkstra SPF.
- Builds LSDB from topology
- Runs Dijkstra from each router over link costs
- Installs routes with protocol "OSPF"
"""
import heapq
from .base import RoutingProtocol
from ..models.topology import Topology
from ..models.routing_table import RouteEntry


class OSPF(RoutingProtocol):
    name = "OSPF"

    def run(self, topology: Topology) -> dict:
        self._broadcast_connected(topology)

        # Build adjacency graph: node -> [(nbr, cost, iface_on_self, nbr_ip)]
        graph = {rid: [] for rid in topology.routers}
        for rid, r in topology.routers.items():
            if r.status != "up":
                continue
            for nbr_id, iface, cost, _delay in topology.router_neighbors(rid):
                nbr = topology.routers.get(nbr_id)
                if not nbr or nbr.status != "up":
                    continue
                nbr_iface_name = _iface_of(topology, nbr_id, rid)
                nbr_iface = nbr.interfaces.get(nbr_iface_name)
                nbr_ip = nbr_iface.ip if nbr_iface else "0.0.0.0"
                graph[rid].append((nbr_id, cost, iface, nbr_ip))

        # Dijkstra from each router
        for rid, r in topology.routers.items():
            if r.status != "up":
                continue
            dist, prev = self._dijkstra(graph, rid)

            for dest_rid, d in dist.items():
                if dest_rid == rid or d == float("inf"):
                    continue
                dest_router = topology.routers.get(dest_rid)
                if not dest_router or dest_router.status != "up":
                    continue

                first_neighbor, out_iface, next_hop = self._first_hop(
                    prev, rid, dest_rid, graph)
                if first_neighbor is None:
                    continue

                # Install routes to all networks connected to dest_router
                for (net, mask), e in list(dest_router.table.entries.items()):
                    if e.protocol != "Connected":
                        continue
                    r.table.add(RouteEntry(
                        destination=net, mask=mask,
                        next_hop=next_hop,
                        out_interface=out_iface,
                        metric=int(d),
                        protocol="OSPF",
                    ))

        return {
            rid: [e.to_dict() for e in r.table.entries.values()
                  if e.protocol == "OSPF"]
            for rid, r in topology.routers.items()
        }

    def _dijkstra(self, graph, src):
        dist = {n: float("inf") for n in graph}
        prev = {n: None for n in graph}
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for (v, cost, iface, nbr_ip) in graph.get(u, []):
                nd = d + cost
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = (u, iface, nbr_ip)
                    heapq.heappush(pq, (nd, v))
        return dist, prev

    def _first_hop(self, prev, src, dst, graph):
        """
        Reconstruct the shortest-path tree from src toward dst and
        return (first_neighbor, out_iface_on_src, next_hop_ip).
        """
        nodes = []
        cur = dst
        while cur is not None and cur != src:
            step = prev.get(cur)
            if step is None:
                return None, None, None
            nodes.append(cur)
            cur = step[0]
        if not nodes:
            return None, None, None

        first_neighbor = nodes[-1]   # node adjacent to src on the path
        for (v, cost, iface, nbr_ip) in graph.get(src, []):
            if v == first_neighbor:
                return first_neighbor, iface, nbr_ip
        return None, None, None


def _iface_of(topo, rid, nbr_id):
    for l in topo.links.values():
        if l.a == rid and l.b == nbr_id:
            return l.b_iface
        if l.b == rid and l.a == nbr_id:
            return l.a_iface
    return ""