# tests/test_topology.py
from routing_sim.models.topology import Topology
from routing_sim.models.router import Router
from routing_sim.models.link import Link


def test_remove_router_removes_links():
    t = Topology()
    t.add_router(Router(id="R1", hostname="R1"))
    t.add_router(Router(id="R2", hostname="R2"))
    t.add_link(Link("L", "R1", "R2", "G0/0", "G0/0"))
    t.remove_router("R1")
    assert "R1" not in t.routers
    assert "L" not in t.links