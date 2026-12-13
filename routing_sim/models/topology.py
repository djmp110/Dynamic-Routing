from dataclasses import dataclass, field
from .router import Router
from .link import Link
from .network import Network          # <-- add this line, remove the local Network class

@dataclass
class Topology:
    routers: dict = field(default_factory=dict)
    networks: dict = field(default_factory=dict)
    links: dict = field(default_factory=dict)

    def add_router(self, r):  self.routers[r.id] = r
    def add_link(self, l):    self.links[l.id] = l
    def add_network(self, n): self.networks[n.id] = n

    def remove_router(self, rid):
        self.routers.pop(rid, None)
        self.links = {k: v for k, v in self.links.items()
                      if v.a != rid and v.b != rid}
        self.networks = {k: v for k, v in self.networks.items()
                         if v.attached_to[0] != rid}

    def router_neighbors(self, rid):
        out = []
        for l in self.links.values():
            if l.status != "up":
                continue
            if l.a == rid:
                out.append((l.b, l.a_iface, l.cost, l.delay))
            elif l.b == rid:
                out.append((l.a, l.b_iface, l.cost, l.delay))
        return out