import pytest
from routing_sim.models.topology import Topology
from routing_sim.models.router import Router
from routing_sim.models.interface import Interface
from routing_sim.models.link import Link
from routing_sim.protocols.ospf import OSPF

def build_3_router_topo():
    t = Topology()
    for rid, ips in [
        ("R1", [("G0/0","10.0.12.1","255.255.255.0"),("G0/1","10.0.1.1","255.255.255.0")]),
        ("R2", [("G0/0","10.0.12.2","255.255.255.0"),("G0/1","10.0.23.2","255.255.255.0")]),
        ("R3", [("G0/0","10.0.23.3","255.255.255.0"),("G0/1","10.0.3.3","255.255.255.0")]),
    ]:
        r = Router(id=rid, hostname=rid)
        for n, ip, m in ips:
            r.interfaces[n] = Interface(name=n, ip=ip, mask=m)
        t.add_router(r)
    t.add_link(Link("L12","R1","R2","G0/0","G0/0", cost=10))
    t.add_link(Link("L23","R2","R3","G0/1","G0/0", cost=10))
    return t

def test_ospf_learns_remote_network():
    topo = build_3_router_topo()
    OSPF().run(topo)
    r1_routes = {e.destination for e in topo.routers["R1"].table.entries.values()
                 if e.protocol == "OSPF"}
    assert "10.0.3.0" in r1_routes
    assert "10.0.23.0" in r1_routes

def test_ospf_prefers_lower_cost_path():
    topo = build_3_router_topo()
    # add a second, cheaper path R1-R3 directly
    topo.routers["R1"].interfaces["G0/2"] = Interface(name="G0/2", ip="10.0.13.1", mask="255.255.255.0")
    topo.routers["R3"].interfaces["G0/2"] = Interface(name="G0/2", ip="10.0.13.3", mask="255.255.255.0")
    topo.add_link(Link("L13","R1","R3","G0/2","G0/2", cost=1))
    OSPF().run(topo)
    entry = [e for e in topo.routers["R1"].table.entries.values()
             if e.destination == "10.0.3.0" and e.protocol == "OSPF"][0]
    assert entry.out_interface == "G0/2"   # cheaper direct path
    assert entry.metric == 1