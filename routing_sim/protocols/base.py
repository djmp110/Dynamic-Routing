from abc import ABC, abstractmethod
from ..models.topology import Topology

class RoutingProtocol(ABC):
    name: str = "base"

    @abstractmethod
    def run(self, topology: Topology) -> dict:
        """Run the protocol to convergence. Return per-router learned routes."""
        ...

    def _broadcast_connected(self, topo: Topology) -> None:
        for r in topo.routers.values():
            r.install_connected_routes()