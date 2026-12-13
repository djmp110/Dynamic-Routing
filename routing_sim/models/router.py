from dataclasses import dataclass, field
from .interface import Interface
from .routing_table import RoutingTable, RouteEntry

@dataclass
class Router:
    id: str
    hostname: str
    interfaces: dict[str, Interface] = field(default_factory=dict)
    table: RoutingTable = None
    protocol: str = "none"     # "rip" | "ospf" | "eigrp" | "none"
    router_id: str = ""        # for OSPF/EIGRP
    status: str = "up"

    def __post_init__(self):
        if self.table is None:
            self.table = RoutingTable(self.id)
        if not self.router_id:
            self.router_id = self.id

    def install_connected_routes(self):
        for iface in self.interfaces.values():
            if iface.status == "up" and iface.network:
                self.table.add(RouteEntry(
                    destination=iface.network, mask=iface.mask,
                    next_hop="0.0.0.0", out_interface=iface.name,
                    metric=0, protocol="Connected", ad=0
                ))

    def neighbors(self) -> list[tuple[str, str, int]]:
        """(neighbor_router_id, iface_name, cost) via links — filled by controller."""
        return []