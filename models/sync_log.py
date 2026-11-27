
from datetime import datetime
from config.database import db


class sync_log(db.Model):

    __tablename__ = "sync_logs"

    sync_id = db.Column(db.Integer, primary_key=True)

    sync_type = db.Column(db.String(50), nullable=False)

    records_synced = db.Column(db.Integer, default=0)

    sync_status = db.Column(db.String(30), nullable=False)

    error_message = db.Column(db.Text)

    synced_at = db.Column(db.DateTime, default=datetime.utcnow)
