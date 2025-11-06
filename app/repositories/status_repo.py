from app.db_drivers import postgres_driver_sync
from app.models.models import Status

class StatusRepository:
    @staticmethod
    def create_status(data: dict, conn=None):
        sql = f"""
        INSERT INTO {Status.__tablename__} (
            status_id, business_id, ting_id, type,
            status_name, is_default, is_active,
            created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
        RETURNING *
        """
        params = [
            data["status_id"],
            data["business_id"],
            data["ting_id"],
            data["type"],
            data["status_name"],
            data.get("is_default", True),
            data.get("is_active", True),
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def get_all_status(business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {Status.__tablename__}
        WHERE business_id = %s AND ting_id = %s
        ORDER BY created_at DESC
        """
        return postgres_driver_sync.execute_query(sql, [business_id, ting_id], conn=conn)
    
    @staticmethod
    def get_statuses(
        business_id: str,
        ting_id: str,
        search: str = None,
        is_active: bool = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        per_page: int = 10,
        conn=None
    ):
        """
        Ambil daftar status berdasarkan filter, sorting, dan pagination.
        """
        table = Status.__tablename__

        # 🧩 Filter dasar
        sql = f"SELECT * FROM {table} WHERE business_id = %s AND ting_id = %s"
        params = [business_id, ting_id]

        # 🔍 Filter is_active
        if is_active is not None:
            sql += " AND is_active = %s"
            params.append(is_active)

        # 🔍 Filter pencarian berdasarkan status_name
        if search:
            sql += " AND status_name ILIKE %s"
            params.append(f"%{search}%")

        # 🧭 Sorting
        valid_sort_columns = {"status_name", "type", "is_default", "created_at", "updated_at"}
        if sort_by not in valid_sort_columns:
            sort_by = "created_at"
        sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"
        sql += f" ORDER BY {sort_by} {sort_order}"

        # 📄 Pagination
        offset = (page - 1) * per_page
        sql += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        # 📦 Eksekusi query utama
        statuses = postgres_driver_sync.execute_query(sql, params, conn=conn)

        # 🔢 Hitung total data (untuk pagination)
        count_sql = f"SELECT COUNT(*) as total FROM {table} WHERE business_id = %s AND ting_id = %s"
        count_params = [business_id, ting_id]

        if is_active is not None:
            count_sql += " AND is_active = %s"
            count_params.append(is_active)
        if search:
            count_sql += " AND status_name ILIKE %s"
            count_params.append(f"%{search}%")

        total_count = postgres_driver_sync.execute_query(count_sql, count_params, conn=conn)[0]["total"]

        return statuses, total_count


    @staticmethod
    def get_by_id(status_id: str, conn=None):
        sql = f"SELECT * FROM {Status.__tablename__} WHERE status_id = %s"
        return postgres_driver_sync.execute_query(sql, [status_id], conn=conn)
    
    @staticmethod
    def get_by_name(status_name: str, business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {Status.__tablename__}
        WHERE status_name = %s AND business_id = %s AND ting_id = %s
        """
        return postgres_driver_sync.execute_query(sql, [status_name, business_id, ting_id], conn=conn)

    @staticmethod
    def update_status(status_id: str, data: dict, conn=None):
        sql = f"""
        UPDATE {Status.__tablename__}
        SET type = %s,
            status_name = %s,
            is_default = %s,
            is_active = %s,
            updated_at = NOW()
        WHERE status_id = %s
        RETURNING *
        """
        params = [
            data["type"],
            data["status_name"],
            data.get("is_default", True),
            data.get("is_active", True),
            status_id,
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)
    
    @staticmethod
    def update_status_partial(status_id: str, data: dict, conn=None):
        set_clauses = []
        params = []

        # Loop semua field yang dikirim di payload
        for k, v in data.items():
            set_clauses.append(f"{k} = %s")
            params.append(v)

        # Tambahkan id di akhir untuk WHERE clause
        params.append(status_id)

        sql = f"""
            UPDATE status
            SET {', '.join(set_clauses)}, updated_at = NOW()
            WHERE status_id = %s
            RETURNING *
        """

        result = postgres_driver_sync.execute_returning(sql, params, conn=conn)
        return result

    @staticmethod
    def delete_status(status_id: str, conn=None):
        sql = f"DELETE FROM {Status.__tablename__} WHERE status_id = %s"
        return postgres_driver_sync.execute(sql, [status_id], conn=conn)
