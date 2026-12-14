"""Structured results, so the model gets a clear answer instead of a traceback."""
import logging
from typing import Callable

from pydantic import ValidationError

log = logging.getLogger(__name__)


class TaskNotFound(Exception):
    pass


def _fail(code: str, message: str, hint: str) -> dict:
    return {"ok": False, "error": {"code": code, "message": message, "hint": hint}}


def run(action: Callable[[], object]) -> dict:
    try:
        return {"ok": True, "data": action()}
    except TaskNotFound as e:
        return _fail("NOT_FOUND", str(e), "Call list_tasks to see existing ids.")
    except ValidationError as e:
        return _fail("INVALID_INPUT", str(e), "Use a 1-200 char title and a YYYY-MM-DD date.")
    except Exception as e:  # last resort: the model always gets an answer
        log.exception("tool failed")
        return _fail("STORAGE_ERROR", str(e), "Check the files in the TASKS folder.")
