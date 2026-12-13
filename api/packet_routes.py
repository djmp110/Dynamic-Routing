from flask import Blueprint, request, jsonify
from routing_sim.engine.controller import get_controller
from routing_sim.engine.forwarding import forward_packet

packet_bp = Blueprint("packet", __name__)
ctl = get_controller()

@packet_bp.post("/<tid>/send")
def send(tid):
    d = request.json
    topo = ctl.get(tid)
    result = forward_packet(topo, d["src"], d["dst"])
    return jsonify(result)