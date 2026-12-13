from flask import Blueprint, request, jsonify
from routing_sim.engine.controller import get_controller

protocol_bp = Blueprint("protocol", __name__)
ctl = get_controller()

@protocol_bp.post("/<tid>/run")
def run_protocol(tid):
    proto = request.json.get("protocol", "ospf").lower()
    result = ctl.run_protocol(tid, proto)
    return jsonify({"ok": True, "protocol": proto, "routes": result})