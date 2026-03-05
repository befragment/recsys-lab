from typing import Sequence, Any, Optional
from datetime import datetime, timezone, date


def _safe_idx_float(arr: Sequence[Any], i: int) -> Optional[float]:
    try:
        v = arr[i]
        return float(v) if v is not None else None
    except Exception:
        return None


def _opt_float(v: Any) -> Optional[float]:
    try:
        return float(v) if v is not None else None
    except Exception:
        return None


def _iso_to_utc_z(ts: str) -> str:
    """
    Превращает 'YYYY-MM-DDTHH:MM' или 'YYYY-MM-DDTHH:MM:SS' (UTC) в 'YYYY-MM-DDTHH:MM:SSZ'.
    Open-Meteo возвращает без 'Z' -> приводим к виду MET.
    """
    # пытаемся распарсить с секундами и без
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            dt = datetime.strptime(ts, fmt).replace(tzinfo=timezone.utc)
            return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            continue
    # если не распарсилось — вернем как есть
    return ts


def _is_6h_mark(ts_z: str) -> bool:
    """
    Возвращает True, если метка — ровно 00/06/12/18 UTC.
    На вход ожидаем строку с 'Z' (но на случай без 'Z' тоже парсим).
    """
    s = ts_z.removesuffix("Z")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.hour in (0, 6, 12, 18)
        except ValueError:
            continue
    return False


def _today_utc() -> date:
    return datetime.now(timezone.utc).date()