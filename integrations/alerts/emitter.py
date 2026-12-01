"""Send signed C4 webhook events without blocking the engine."""
from dataclasses import dataclass
import hashlib
import hmac
import json
import logging
import queue
import threading

import httpx

from shared.config import settings


log = logging.getLogger(__name__)
EVENTS = frozenset({"incident.opened", "agent.paused", "agent.killed", "tool.held", "agent.healed"})
SEVERITIES = {"warn": 1, "critical": 2}
FIELDS = ("event", "agent_id", "severity", "reason", "dollars_saved", "dashboard_url", "ts")
TIMEOUT_SECONDS = 3.0
MAX_PENDING = 1000


@dataclass(frozen=True)
class Delivery:
    url: str
    body: bytes
    signature: str


_queue: queue.Queue = queue.Queue(maxsize=MAX_PENDING)
_thread: threading.Thread | None = None
_lock = threading.Lock()


def _deliver(delivery: Delivery) -> None:
    headers = {"Content-Type": "application/json", "X-CS-Signature": delivery.signature}
    for attempt in range(2):
        try:
            response = httpx.post(delivery.url, content=delivery.body, headers=headers, timeout=TIMEOUT_SECONDS)
            if response.status_code < 400:
                return
            if response.status_code < 500 or attempt == 1:
                log.warning("Alert webhook returned HTTP %d", response.status_code)
                return
        except httpx.TimeoutException:
            if attempt == 1:
                log.warning("Alert webhook timed out after retry")
        except httpx.HTTPError:
            log.warning("Alert webhook delivery failed")
            return


def _work() -> None:
    while True:
        item = _queue.get()
        try:
            if isinstance(item, threading.Event):
                item.set()
            else:
                _deliver(item)
        except Exception:
            log.warning("Alert delivery worker encountered an error")
        finally:
            _queue.task_done()


def emit(event: dict) -> None:
    """Queue a signed event, silently ignoring disabled or filtered alerts."""
    global _thread
    try:
        if not getattr(settings, "alerts_enabled", False):
            return
        url = getattr(settings, "webhook_url", "")
        secret = getattr(settings, "webhook_secret", "")
        threshold = getattr(settings, "alert_min_severity", "warn")
        if not url or not secret or threshold not in SEVERITIES:
            log.warning("Alert webhook is not configured")
            return
        if event.get("event") not in EVENTS or event.get("severity") not in SEVERITIES:
            log.warning("Invalid alert event or severity")
            return
        if SEVERITIES[event["severity"]] < SEVERITIES[threshold]:
            return
        body = json.dumps({field: event[field] for field in FIELDS}, ensure_ascii=False,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
        signature = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
        with _lock:
            if _thread is None or not _thread.is_alive():
                _thread = threading.Thread(target=_work, name="alert-webhook", daemon=True)
                _thread.start()
            _queue.put_nowait(Delivery(url, body, signature))
    except queue.Full:
        log.warning("Alert queue is full; alert was dropped")
    except Exception:
        log.warning("Could not enqueue alert")


def flush(timeout: float = 5.0) -> bool:
    """Wait for queued alerts submitted before this call; intended for shutdown and tests."""
    barrier = threading.Event()
    with _lock:
        if _thread is None or not _thread.is_alive():
            return True
        try:
            _queue.put_nowait(barrier)
        except queue.Full:
            return False
    return barrier.wait(timeout)
