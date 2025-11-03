"""
Driver PostgreSQL generasi-terbaru untuk Flask (sync & async).

Fitur:
- Menggunakan `psycopg 3` (mendukung *sync* maupun *async*).
- *Pooling* otomatis: minimum 2 koneksi, maksimum 20 (bisa diubah di Config).
- Retry & reconnect bawaan, timeout 30 detik.
- Mengembalikan hasil query langsung dalam bentuk `dict`.
- Menyediakan dua kelas:
  - `PostgresDriverSync`   → untuk service & repository lama
  - `PostgresDriverAsync`  → untuk route async Flask 3.x
- Logging terstruktur (JSON) untuk setiap operasi.
- Transaction management yang aman.

Cara pakai (sync)
-----------------
from app.shared.db_drivers.postgres import postgres_driver_sync
postgres_driver_sync.init_app(app)

    with postgres_driver_sync.transaction() as conn:
        rows = postgres_driver_sync.execute_query(
            "SELECT * FROM products WHERE price > %s", [1000], conn=conn
        )

Cara pakai (async)
------------------
from app.shared.db_drivers.postgres import postgres_driver_async
postgres_driver_async.init_app(app)

    await postgres_driver_async.open()
    rows = await postgres_driver_async.execute_query(
        "SELECT * FROM products LIMIT 10"
    )
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager, contextmanager
from typing import Any, Dict, List, Optional, Sequence, Union, cast

import tenacity
from psycopg import Connection, OperationalError
from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool, ConnectionPool
from sqlalchemy.engine import make_url

from app.helpers.logger_helpers import json_logger
from app.middleware.error_handler import DatabaseError

# ---------- Konfigurasi retry ----------
_sync_retry = tenacity.retry(
    stop=tenacity.stop_after_attempt(3),
    wait=tenacity.wait_exponential(multiplier=1, min=1, max=10),
    retry=tenacity.retry_if_exception_type(OperationalError),
    reraise=True,
)

_async_retry = tenacity.retry(
    stop=tenacity.stop_after_attempt(3),
    wait=tenacity.wait_exponential(multiplier=1, min=1, max=10),
    retry=tenacity.retry_if_exception_type(OperationalError),
    reraise=True,
)


class PostgresDriverSync:
    """
    Driver PostgreSQL *synchronous* berbasis psycopg 3.

    Kelas ini mengelola connection-pool, eksekusi query, dan transaksi atomic
    untuk lingkungan Flask yang belum menggunakan async.
    """

    _pool: Optional[ConnectionPool] = None

    def init_app(self, app) -> None:
        """Inisialisasi connection-pool berdasarkan konfigurasi Flask."""
        url = make_url(app.config["DATABASE_URL"])
        dsn = make_conninfo(
            host=url.host,
            port=url.port,
            dbname=url.database,
            user=url.username,
            password=url.password,
        )
        self._pool = ConnectionPool(
            conninfo=dsn,
            min_size=app.config.get("POOL_MIN", 2),
            max_size=app.config.get("POOL_MAX", 20),
            timeout=app.config.get("POOL_TIMEOUT", 30),
            max_lifetime=app.config.get("POOL_MAX_LIFETIME", 3600),
            check=ConnectionPool.check_connection,
            kwargs={"row_factory": dict_row, "autocommit": False},
        )
        json_logger.info(
            "PostgreSQL sync pool initialized",
            extra={
                "host": "***",
                "port": url.port,
                "database": "***",
                "pool_min": app.config.get("POOL_MIN", 2),
                "pool_max": app.config.get("POOL_MAX", 20),
                "pool_timeout": app.config.get("POOL_TIMEOUT", 30),
                "max_lifetime": app.config.get("POOL_MAX_LIFETIME", 3600),
            },
        )

    @contextmanager
    def transaction(self):
        """
        Context-manager transaksi atomic.
        """
        if not self._pool:
            raise RuntimeError("PostgresDriverSync belum di-init")
        start = time.perf_counter()
        json_logger.debug("Starting sync transaction")
        with self._pool.connection() as conn:
            try:
                yield conn
                conn.commit()
                json_logger.debug(
                    "Sync transaction committed",
                    extra={
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2)
                    },
                )
            except Exception as e:
                conn.rollback()
                json_logger.error(
                    "Sync transaction failed",
                    extra={
                        "error": str(e),
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                    },
                )
                raise

    @_sync_retry
    def _execute(
        self,
        sql: str,
        params: Optional[Sequence[Any]] = None,
        *,
        returning: bool = False,
        conn: Optional[Connection] = None,
    ) -> Union[List[Dict[str, Any]], Dict[str, Any], int, None]:
        """
        Helper internal untuk mengeksekusi perintah SQL.

        Return:
            List[Dict] untuk SELECT,
            Dict untuk RETURNING,
            int untuk INSERT/UPDATE/DELETE
        """
        start = time.perf_counter()
        
        def execute_with_connection(connection):
            try:
                with connection.cursor() as cur:
                    cur.execute(sql, params)
                    if returning:
                        row = cur.fetchone()
                        return dict(row) if row else None

                    if cur.description:
                        rows = [dict(r) for r in cur.fetchall()]
                        json_logger.debug(
                            "Select query executed",
                            extra={
                                "rows": len(rows),
                                "duration_ms": round(
                                    (time.perf_counter() - start) * 1000, 2
                                ),
                            },
                        )
                        return rows

                    rowcount = cur.rowcount
                    json_logger.debug(
                        "Modify query executed",
                        extra={
                            "rows": rowcount,
                            "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                        },
                    )
                    return rowcount
            except OperationalError as e:
                json_logger.error(
                    "Operational error",
                    extra={
                        "error": str(e),
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                    },
                )
                raise DatabaseError(str(e)) from e
        
        if conn is None:
            if self._pool is None:
                raise RuntimeError("PostgresDriverSync belum di-init")
            with self._pool.connection() as connection:
                return execute_with_connection(connection)
        else:
            return execute_with_connection(conn)

    def execute(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> int:
        """Jalankan INSERT/UPDATE/DELETE dan kembalikan jumlah baris terpengaruh."""
        result = self._execute(sql, params, returning=False, conn=conn)
        return cast(int, result)

    def execute_returning(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> Optional[Dict[str, Any]]:
        """Jalankan perintah SQL dengan RETURNING dan kembalikan satu dict."""
        result = self._execute(sql, params, returning=True, conn=conn)
        return cast(Optional[Dict[str, Any]], result)

    def execute_query(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> List[Dict[str, Any]]:
        """Jalankan SELECT dan kembalikan list[dict]."""
        result = self._execute(sql, params, returning=False, conn=conn)
        return cast(List[Dict[str, Any]], result)


class PostgresDriverAsync:
    """
    Driver PostgreSQL *asynchronous* berbasis psycopg 3.
    """

    _pool: Optional[AsyncConnectionPool] = None

    def init_app(self, app) -> None:
        """Inisialisasi async pool."""
        url = make_url(app.config["DATABASE_URL"])
        dsn = make_conninfo(
            host=url.host,
            port=url.port,
            dbname=url.database,
            user=url.username,
            password=url.password,
        )
        self._pool = AsyncConnectionPool(
            conninfo=dsn,
            min_size=app.config.get("POOL_MIN", 2),
            max_size=app.config.get("POOL_MAX", 20),
            timeout=app.config.get("POOL_TIMEOUT", 30),
            max_lifetime=app.config.get("POOL_MAX_LIFETIME", 3600),
            check=AsyncConnectionPool.check_connection,
            kwargs={"row_factory": dict_row, "autocommit": False},
            open=False,
        )
        json_logger.info(
            "PostgreSQL async pool initialized",
            extra={
                "host": "***",
                "port": url.port,
                "database": "***",
                "pool_min": app.config.get("POOL_MIN", 2),
                "pool_max": app.config.get("POOL_MAX", 20),
                "pool_timeout": app.config.get("POOL_TIMEOUT", 30),
                "max_lifetime": app.config.get("POOL_MAX_LIFETIME", 3600),
            },
        )

    async def open(self) -> None:
        if self._pool:
            await self._pool.open()
            json_logger.info("PostgreSQL async pool opened")

    async def close(self) -> None:
        if self._pool:
            await self._pool.close()
            json_logger.info("PostgreSQL async pool closed")

    @asynccontextmanager
    async def transaction(self):
        """Context-manager transaksi atomic."""
        if self._pool is None:
            raise RuntimeError("PostgresDriverAsync belum di-init")
        start = time.perf_counter()
        json_logger.debug("Starting async transaction")
        async with self._pool.connection() as conn:
            try:
                yield conn
                await conn.commit()
                json_logger.debug(
                    "Async transaction committed",
                    extra={
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2)
                    },
                )
            except Exception as e:
                await conn.rollback()
                json_logger.error(
                    "Async transaction failed",
                    extra={
                        "error": str(e),
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                    },
                )
                raise

    @_async_retry
    async def execute(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> int:
        """Jalankan INSERT/UPDATE/DELETE dan kembalikan jumlah baris terpengaruh."""
        if self._pool is None:
            raise RuntimeError("PostgresDriverAsync belum di-init")
        target = conn if conn else self._pool.connection()
        async with target as connection:
            async with connection.cursor() as cur:
                await cur.execute(sql, params)
                rowcount = cur.rowcount
                json_logger.debug(
                    "Async modify executed",
                    extra={
                        "rows": rowcount,
                        "duration_ms": round(time.perf_counter() * 1000, 2),
                    },
                )
                return cast(int, rowcount)

    @_async_retry
    async def execute_returning(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> Optional[Dict[str, Any]]:
        """Jalankan perintah SQL dengan RETURNING dan kembalikan satu dict."""
        if self._pool is None:
            raise RuntimeError("PostgresDriverAsync belum di-init")
        target = conn if conn else self._pool.connection()
        async with target as connection:
            async with connection.cursor() as cur:
                await cur.execute(sql, params)
                row = await cur.fetchone()
                result = dict(row) if row else None
                json_logger.debug(
                    "Async returning executed",
                    extra={
                        "rows": 1 if result else 0,
                        "duration_ms": round(time.perf_counter() * 1000, 2),
                    },
                )
                return result

    @_async_retry
    async def execute_query(
        self, sql: str, params: Optional[Sequence[Any]] = None, *, conn=None
    ) -> List[Dict[str, Any]]:
        """Jalankan SELECT dan kembalikan list[dict]."""
        if self._pool is None:
            raise RuntimeError("PostgresDriverAsync belum di-init")
        target = conn if conn else self._pool.connection()
        async with target as connection:
            async with connection.cursor() as cur:
                await cur.execute(sql, params)
                rows = [dict(r) for r in await cur.fetchall()]
                json_logger.debug(
                    "Async select executed",
                    extra={
                        "rows": len(rows),
                        "duration_ms": round(time.perf_counter() * 1000, 2),
                    },
                )
                return rows


postgres_driver_sync = PostgresDriverSync()
postgres_driver_async = PostgresDriverAsync()
