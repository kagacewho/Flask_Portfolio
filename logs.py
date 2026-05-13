from datetime import datetime
from extensions import mongo


def log_action(login, action, result="Успешно"):
    try:
        now = datetime.now()
        log_entry = {
            "login": login or "anonymous",
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "action": action,
            "result": result
        }
        mongo.db.logs.insert_one(log_entry)
    except Exception as e:
        print(f"[LOG ERROR] Не удалось записать лог: {e}")