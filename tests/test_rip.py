from routing_sim.models.topology import Topology
from routing_sim.models.router import Router
from routing_sim.models.interface import Interface
from routing_sim.models.link import Link
from routing_sim.protocols.rip import RIP

def test_rip_counts_hops():
    t = Topology()
    r1 = Router(id="R1", hostname="R1"); r1.interfaces["G0/0"] = Interface("G0/0","10.0.12.1","255.255.255.0")
    r2 = Router(id="R2", hostname="R2"); r2.interfaces["G0/0"] = Interface("G0/0","10.0.12.2","255.255.255.0")
    r2.interfaces["G0/1"] = Interface("G0/1","10.0.2.2","255.255.255.0")
    t.add_router(r1); t.add_router(r2)
    t.add_link(Link("L","R1","R2","G0/0","G0/0"))
    RIP().run(t)
    entries = [e for e in r1.table.entries.values() if e.protocol=="RIP"]
    assert any(e.destination=="10.0.2.0" and e.metric==1 for e in entries)