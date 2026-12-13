import json
import logging
from datetime import datetime, timezone

from flask import request
from flask_login import current_user

security_logger = logging.getLogger("security")


def security_event(event, outcome, **details):
    """Jedan sigurnosni događaj kao jedan JSON redak (Z-16, Z-17).

    Detalji se predaju kao pojedinačni argumenti. Lozinke, kolačići, tokeni i sadržaj
    dokumenata ovdje se nikad ne predaju. json.dumps escapira nove retke.
    """
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "event": event,
        "outcome": outcome,
        "user": current_user.username if current_user.is_authenticated else None,
        "ip": request.remote_addr,
        "path": request.path,
        **details,
    }
    security_logger.info(json.dumps(record, ensure_ascii=False))
