import json
from datetime import datetime
from .database import db


class SavedTopology(db.Model):
    __tablename__ = "saved_topologies"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    payload = db.Column(db.Text, nullable=False)   # JSON snapshot
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "payload": json.loads(self.payload),
            "created_at": self.created_at.isoformat(),
        }


class SimulationRun(db.Model):
    __tablename__ = "simulation_runs"
    id = db.Column(db.Integer, primary_key=True)
    topology_id = db.Column(db.String(64))
    action = db.Column(db.String(64))     # run_protocol / send_packet / failure
    detail = db.Column(db.Text)           # JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "topology_id": self.topology_id,
            "action": self.action,
            "detail": json.loads(self.detail or "{}"),
            "created_at": self.created_at.isoformat(),
        }


class LearningProgress(db.Model):
    __tablename__ = "learning_progress"
    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.String(64), unique=True, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    score = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)