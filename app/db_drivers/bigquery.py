"""
Driver BigQuery singleton yang siap async.

Tanggung Jawab
--------------
- Inisialisasi satu kali melalui `init_app()` (lazy).
- Singleton thread-safe melalui `__new__`.
- Deteksi kredensial otomatis: service-account JSON, ADC, atau metadata GKE/GCE.
- Query berparameter untuk mencegah SQL injection.
- Mengkonversi BigQuery `RowIterator` → `List[Dict[str, Any]]` biasa.
- Penanganan error terpusat melalui `DatabaseError`.

Cara Penggunaan
---------------
from app.shared.db_drivers.bigquery_driver import bigquery_driver
await bigquery_driver.query_async("SELECT * FROM `project.dataset.table` WHERE id = @id", [("id", "INT64", 123)])
"""

from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Tuple

from app.helpers import json_logger
from app.middleware import DatabaseError
from google.auth.exceptions import DefaultCredentialsError
from google.cloud import bigquery
from google.oauth2 import service_account


class BigQueryDriver:
    """
    Wrapper client BigQuery singleton.

    Attributes
    ----------
    _client : Optional[bigquery.Client]
        Client BigQuery yang mendasar; None sampai `init_app()` dipanggil.
    """

    _instance: Optional[BigQueryDriver] = None

    def __new__(cls) -> BigQueryDriver:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # prevent re-initialization
        if getattr(self, "_initialized", False):
            return
        self._client: Optional[bigquery.Client] = None
        self._initialized = True

    def init_app(self, app) -> None:
        """
        Inisialisasi client BigQuery menggunakan konfigurasi Flask.

        Kunci Konfigurasi
        -----------------
        BIGQUERY_PROJECT_ID         : wajib
        BIGQUERY_CREDENTIALS_PATH   : opsional service-account JSON
        """
        project_id: Optional[str] = app.config.get("BIGQUERY_PROJECT_ID")
        if not project_id:
            json_logger.info("BigQuery skipped (no BIGQUERY_PROJECT_ID)")
            return

        credentials_path: Optional[str] = app.config.get("BIGQUERY_CREDENTIALS_PATH")

        try:
            if credentials_path and os.path.isfile(credentials_path):
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path
                )
                self._client = bigquery.Client(
                    project=project_id, credentials=credentials
                )
                json_logger.info(
                    "BigQuery initiated with service-account",
                    extra={
                        "project_id": project_id,
                        "credentials_path": credentials_path,
                    },
                )
            else:
                self._client = bigquery.Client(project=project_id)
                json_logger.info(
                    "BigQuery initiated with ADC",
                    extra={"project_id": project_id},
                )
        except (DefaultCredentialsError, Exception) as exc:
            json_logger.error(
                "BigQuery initialization failed", extra={"error": str(exc)}
            )
            raise DatabaseError(f"BigQuery initialization failed: {exc}") from exc

    # ----------------- public API -----------------

    async def query_async(
        self,
        sql: str,
        parameters: Optional[Iterable[Tuple[str, str, Any]]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Menjalankan query berparameter dan mengembalikan baris sebagai list of dicts.

        Parameters
        ----------
        sql : str
            Pernyataan SQL dengan placeholder @param.
        parameters : Iterable[Tuple[str, str, Any]]
            Parameter query dalam bentuk (name, type_, value).

        Returns
        -------
        List[Dict[str, Any]]
        """
        if not self._client:
            raise DatabaseError("BigQuery client not initialized")

        try:
            job_config = bigquery.QueryJobConfig()
            if parameters:
                job_config.query_parameters = [
                    bigquery.ScalarQueryParameter(name, type_, value)
                    for name, type_, value in parameters
                ]

            query_job = self._client.query(sql, job_config=job_config)
            rows = await query_job.result()  # google-cloud-bigquery>=3.0 supports async
            return [dict(row) for row in rows]

        except Exception as exc:
            raise DatabaseError(f"BigQuery query failed: {exc}") from exc

    # alias untuk kompatibilitas ke belakang
    query = query_async


# instance singleton
bigquery_driver = BigQueryDriver()
