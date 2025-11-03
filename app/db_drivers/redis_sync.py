"""
Driver Redis synchronous untuk Flask + gevent.

Fitur:
- Menggunakan redis-py standard dengan gevent monkey patching
- API sync yang kompatibel dengan service layer
- Otomatis serialisasi/deserialisasi JSON
- Error handling yang konsisten
- Singleton pattern untuk efisiensi koneksi
"""

import json
from typing import Any, Dict, List, Optional, Union

import redis

from app.helpers.logger_helpers import json_logger
from app.middleware.error_handler import CacheError

JSONType = Union[Dict[str, Any], List[Dict[str, Any]], str, int, float, bool, None]


class RedisDriverSync:
    """Driver Redis synchronous dengan pattern singleton."""

    _instance: Optional["RedisDriverSync"] = None

    def __new__(cls) -> "RedisDriverSync":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._client: Optional[redis.Redis] = None
        self._app: Optional[Any] = None
        self._initialized = True

    def init_app(self, app: Any) -> None:
        """Mengkonfigurasi koneksi Redis berdasarkan Flask app.config."""
        self._app = app
        self._client = redis.from_url(
            app.config["REDIS_URL"],
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

        json_logger.info(
            "Redis sync initiated successfully",
            extra={
                "REDIS_URL": app.config["REDIS_URL"],
                "decode_responses": True,
                "socket_connect_timeout": 5,
                "socket_timeout": 5,
            },
        )

    def _client_checked(self) -> redis.Redis:
        if self._client is None:
            raise RuntimeError("RedisDriverSync belum di-init")
        return self._client

    # ---------- STRING ----------
    def get(self, key: str) -> Optional[str]:
        """Mengambil nilai string berdasarkan key."""
        try:
            client = self._client_checked()
            return client.get(key)
        except Exception as e:
            raise CacheError(f"Redis sync GET failed: {str(e)}") from e

    def set(self, key: str, value: str, ttl: Optional[int] = None) -> bool:
        """Simpan string dengan TTL opsional."""
        try:
            client = self._client_checked()
            res = client.set(key, value, ex=ttl)
            return bool(res)
        except Exception as e:
            raise CacheError(f"Redis sync SET failed: {str(e)}") from e

    # ---------- JSON ----------
    def get_json(self, key: str) -> Optional[JSONType]:
        """Ambil JSON yang tersimpan lalu di-deserialize."""
        val = self.get(key)
        if val:
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return None
        return None

    def set_json(self, key: str, value: JSONType, ttl: Optional[int] = None) -> bool:
        """Simpan objek JSON-serializable ke Redis."""
        try:
            json_str = json.dumps(value, separators=(",", ":"))
            return self.set(key, json_str, ttl)
        except (TypeError, ValueError) as e:
            raise CacheError(f"JSON serialization failed: {str(e)}") from e
        except Exception as e:
            raise CacheError(f"Redis sync SET JSON failed: {str(e)}") from e

    # ---------- DELETE ----------
    def delete(self, *keys: str) -> int:
        """Hapus keys."""
        try:
            client = self._client_checked()
            return client.delete(*keys)
        except Exception as e:
            raise CacheError(f"Redis sync DELETE failed: {str(e)}") from e


# Singleton instance global
redis_driver_sync = RedisDriverSync()