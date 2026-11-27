
from config.database import db
from models.sync_log import sync_log


class SyncLogDAO:

    def add_log(
        self,
        sync_type,
        records_synced,
        sync_status,
        error_message=None
    ):

        try:
            log = sync_log(
                sync_type=sync_type,
                records_synced=records_synced,
                sync_status=sync_status,
                error_message=error_message
            )

            db.session.add(log)
            db.session.commit()

            return log.sync_id

        except Exception:
            db.session.rollback()
            raise

    def get_all(self):

        return sync_log.query.order_by(
            sync_log.synced_at.desc()
        ).all()

    def get_by_id(self, sync_id):

        return db.session.get(sync_log, sync_id)
