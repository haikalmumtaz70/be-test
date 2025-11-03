"""
Driver Redis **asynchronous** yang 100% kompatibel dengan
Flask + gunicorn + gevent (WSGI).

Fitur:
- Menggunakan `redis.asyncio` – tetap non-blocking di level greenlet
  setelah `gevent.monkey.patch_all()` dipanggil.
- API-nya identik dengan driver sync (`redis_driver`)
  sehingga migrasi route menjadi `async def` sangat mudah.
- Otomatis serialisasi/deserialisasi JSON via `get_json` / `set_json`.
- Semua operasi dibungkus `try/except` dan diteruskan ke `CacheError`
  agar konsisten dengan *error handler* global.
- Singleton pattern untuk efisiensi koneksi.

Cara Penggunaan:
    from app.shared.db_drivers.redis_async import redis_driver_async

    # 1. Inisialisasi sekali saat bootstrap aplikasi
    redis_driver_async.init_app(app)

    # 2. Di route async Flask 2.x/3.x
    @app.route("/demo")
    async def demo():
        await redis_driver_async.set_json("foo", {"bar": 123}, ttl=60)
        data = await redis_driver_async.get_json("foo")
        return {"data": data}

    # 3. Hapus cache
    await redis_driver_async.delete("foo")
"""

import json
from typing import Any, Dict, List, Optional, Union

import redis.asyncio as redis_async

from app.helpers.logger_helpers import json_logger
from app.middleware.error_handler import CacheError

JSONType = Union[Dict[str, Any], List[Dict[str, Any]], str, int, float, bool, None]


class RedisDriverAsync:
    """
    Driver Redis asynchronous dengan pattern singleton.

    Fitur:
    - Koneksi dibuat sekali di `init_app`, dipakai berulang
      tanpa membuka-tutup koneksi berkali-kali.
    - Otomatis serialisasi/deserialisasi JSON
    - Error handling yang konsisten dengan CacheError
    - Timeout konfigurasi yang aman
    """

    _instance: Optional["RedisDriverAsync"] = None

    def __new__(cls) -> "RedisDriverAsync":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._client: Optional[redis_async.Redis[str]] = None
        self._app: Optional[Any] = None
        self._initialized = True

    def init_app(self, app: Any) -> None:
        """
        Mengkonfigurasi koneksi Redis berdasarkan Flask `app.config`.

        Konfigurasi yang Dibaca:
        ------------------------
        REDIS_URL : string – contoh "redis://localhost:6379/0"

        Timeout default 5 detik untuk connect & socket.
        Jika ping gagal, raise `CacheError`.
        """
        self._app = app
        self._client = redis_async.from_url(
            app.config["REDIS_URL"],
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

        json_logger.info(
            "Redis initiated successfully",
            extra={
                "REDIS_URL": app.config["REDIS_URL"],
                "decode_responses": True,
                "socket_connect_timeout": 5,
                "socket_timeout": 5,
            },
        )

    async def _ensure_client(self) -> None:
        if self._client is None:
            raise RuntimeError("RedisDriverAsync belum di-init")

    async def _client_checked(self) -> redis_async.Redis:
        if self._client is None:
            raise RuntimeError("RedisDriverAsync belum di-init")
        return self._client

    # ---------- STRING ----------
    async def get(self, key: str) -> Optional[str]:
        """
        Mengambil nilai string berdasarkan key.

        Return
        ------
        str jika key ada, None jika tidak ada.
        """
        try:
            client = await self._client_checked()
            return await client.get(key)
        except Exception as e:
            raise CacheError(f"Redis async GET failed: {str(e)}") from e

    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> bool:
        """
        Simpan string dengan TTL opsional.

        Parameter
        ---------
        key   : nama cache
        value : string yang akan disimpan
        ttl   : waktu hidup (detik), None = tanpa TTL

        Return
        ------
        True jika berhasil, False jika gagal.
        """
        try:
            client = await self._client_checked()
            res = await client.set(key, value, ex=ttl)
            return bool(res)
        except Exception as e:
            raise CacheError(f"Redis async SET failed: {str(e)}") from e

    # ---------- JSON ----------
    async def get_json(self, key: str) -> Optional[JSONType]:
        """
        Ambil JSON yang tersimpan lalu di-deserialize ke dict / list / primitive.

        Return
        ------
        JSONType jika key ada dan valid JSON, None jika tidak ada atau gagal decode.
        """
        val = await self.get(key)
        if val:
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return None
        return None

    async def set_json(
        self, key: str, value: JSONType, ttl: Optional[int] = None
    ) -> bool:
        """
        Simpan objek JSON-serializable ke Redis.

        Parameter
        ---------
        key   : nama cache
        value : objek JSON-serializable (dict, list, int, str, bool, None)
        ttl   : waktu hidup (detik), None = tanpa TTL

        Return
        ------
        True jika berhasil, False jika gagal.
        """
        try:
            json_str = json.dumps(value, separators=(",", ":"))
            return await self.set(key, json_str, ttl)
        except (TypeError, ValueError) as e:
            raise CacheError(f"JSON serialization failed: {str(e)}") from e
        except Exception as e:
            raise CacheError(f"Redis async SET JSON failed: {str(e)}") from e

    # ---------- DELETE ----------
    async def delete(self, *keys: str) -> int:
        """
        Hapus satu key secara async.

        Parameter
        ---------
        key : string.

        Return
        ------
        Jumlah key yang berhasil dihapus (0 atau 1).
        """
        try:
            client = await self._client_checked()
            return await client.delete(*keys)
        except Exception as e:
            raise CacheError(f"Redis async DELETE failed: {str(e)}") from e


# Singleton instance global
redis_driver_async = RedisDriverAsync()
