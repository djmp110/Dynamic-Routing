"""
SimulationController — single source of truth.
Holds topologies in memory, runs protocols, forwards packets, injects failures.
"""
import uuid
from ..models.topology import Topology
from ..models.router import Router
from ..models.interface import Interface
from ..models.link import Link
from ..models.network import Network
from ..protocols.rip import RIP
from ..protocols.ospf import OSPF
from ..protocols.eigrp import EIGRP

class SimulationController:
    PROTOCOLS = {"rip": RIP, "ospf": OSPF, "eigrp": EIGRP}

    def __init__(self):
        self.topologies: dict[str, Topology] = {}
        self.history: list[dict] = []

    def new_topology(self, name="Untitled") -> str:
        tid = str(uuid.uuid4())[:8]
        self.topologies[tid] = Topology()
        return tid

    def get(self, tid: str) -> Topology:
        if tid not in self.topologies:
            raise ValueError(f"Topology {tid} not found")
        return self.topologies[tid]

    # ----- device management -----
    def add_router(self, tid, rid, hostname, router_id=None):
        topo = self.get(tid)
        topo.add_router(Router(id=rid, hostname=hostname, router_id=router_id or rid))

    def add_interface(self, tid, rid, name, ip, mask, cost=1):
        topo = self.get(tid)
        r = topo.routers[rid]
        r.interfaces[name] = Interface(name=name, ip=ip, mask=mask, cost=cost)

    def add_link(self, tid, lid, a, b, a_iface, b_iface, cost=1, delay=10):
        topo = self.get(tid)
        topo.add_link(Link(id=lid, a=a, b=b, a_iface=a_iface, b_iface=b_iface,
                           cost=cost, delay=delay))

    def add_network(self, tid, nid, name, ip, mask, router_id, iface_name):
        topo = self.get(tid)
        topo.add_network(Network(id=nid, name=name, ip=ip, mask=mask,
                                 attached_to=(router_id, iface_name)))

    # ----- protocol run -----
    def run_protocol(self, tid, proto: str):
        topo = self.get(tid)
        if proto not in self.PROTOCOLS:
            raise ValueError(f"Unknown protocol {proto}")
        # Reset non-connected routes before re-running
        for r in topo.routers.values():
            for k, e in list(r.table.entries.items()):
                if e.protocol != "Connected":
                    del r.table.entries[k]
        proto_obj = self.PROTOCOLS[proto]()
        result = proto_obj.run(topo)
        self.history.append({"action": "run_protocol", "protocol": proto,
                             "topology": tid, "result_size": len(result)})
        return result

    def snapshot(self, tid):
        topo = self.get(tid)
        return {
            "routers": [
                {
                    "id": r.id, "hostname": r.hostname, "status": r.status,
                    "interfaces": {n: vars(i) for n, i in r.interfaces.items()},
                    "table": r.table.to_list(),
                } for r in topo.routers.values()
            ],
            "links": [vars(l) for l in topo.links.values()],
            "networks": [vars(n) for n in topo.networks.values()],
        }

_controller = None
def get_controller() -> SimulationController:
    global _controller
    if _controller is None:
        _controller = SimulationController()
    return _controller