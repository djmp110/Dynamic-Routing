from flask import Blueprint, request, jsonify
from routing_sim.engine.controller import get_controller

failure_bp = Blueprint("failure", __name__)
ctl = get_controller()

@failure_bp.post("/<tid>/link")
def link_failure(tid):
    d = request.json   # {"link_id": "...", "status": "up"|"down"}
    topo = ctl.get(tid)
    if d["link_id"] in topo.links:
        topo.links[d["link_id"]].status = d["status"]
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "link not found"}), 404

@failure_bp.post("/<tid>/router")
def router_failure(tid):
    d = request.json
    topo = ctl.get(tid)
    if d["router"] in topo.routers:
        topo.routers[d["router"]].status = d["status"]
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "router not found"}), 404