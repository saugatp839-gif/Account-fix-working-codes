# Central Firebase Realtime Database storage for REXXGLORY.
# Server-side only: requires a Firebase service-account credential.
import json
import os
import threading
import firebase_admin
from firebase_admin import credentials, db

# The target must be supplied by the deployment environment so this app cannot
# accidentally write to an unrelated Firebase project.
DATABASE_URL_ENV = "https://tempmail-57378-default-rtdb.firebaseio.com"

_ROOT = None
_LOCK = threading.RLock()

def initialize():
    global _ROOT
    with _LOCK:
        if _ROOT is not None:
            return _ROOT
        database_url = os.environ.get(DATABASE_URL_ENV, "").strip()
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL is required and must point to the REXXGLORY Realtime Database")
        existing = firebase_admin._apps.get("[DEFAULT]")
        if existing:
            app = existing
            configured_url = app.options.get("databaseURL")
            if configured_url and configured_url.rstrip("/") != database_url.rstrip("/"):
                raise RuntimeError("Firebase Admin is already initialized with a different database URL")
        else:
            raw = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON")
            if raw:
                try:
                    info = json.loads(raw)
                except Exception as exc:
                    raise RuntimeError("FIREBASE_SERVICE_ACCOUNT_JSON is not valid JSON") from exc
                cred = credentials.Certificate(info)
            else:
                path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
                if not path or not os.path.isfile(path):
                    raise RuntimeError(
                        "Firebase credentials are missing. Set FIREBASE_SERVICE_ACCOUNT_JSON "
                        "to the Firebase service-account JSON, or GOOGLE_APPLICATION_CREDENTIALS "
                        "to its file path. The Firebase web apiKey is not a server credential."
                    )
                cred = credentials.Certificate(path)
            app = firebase_admin.initialize_app(cred, {"databaseURL": database_url})
        _ROOT = db.reference("/", app=app)
        return _ROOT

def _ref(path=""):
    initialize()
    clean = str(path or "").strip("/")
    return db.reference("/" + clean if clean else "/", app=firebase_admin.get_app())

def get(path, default=None):
    value = _ref(path).get()
    return default if value is None else value

def set(path, value):
    _ref(path).set(value)
    return value

def update(path, values):
    _ref(path).update(values)
    return True

def delete(path):
    _ref(path).delete()
    return True

def push(path, value):
    return _ref(path).push(value).key

def transaction(path, updater):
    return _ref(path).transaction(updater)

def increment(path, amount=1, minimum=None):
    def change(current):
        value = (current or 0) + amount
        return max(minimum, value) if minimum is not None else value
    return transaction(path, change)

def list_children(path):
    value = get(path, {})
    return value if isinstance(value, dict) else {}

def health_check():
    # A read confirms that credentials, URL and database rules permit access.
    _ref(".info/connected").get()
    return True
