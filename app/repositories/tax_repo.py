from app.db_drivers import postgres_driver_sync
from app.models.models import Tax

class TaxRepository:
    @staticmethod
    def create_tax(data: dict, conn=None):
        sql = f"""
        INSERT INTO {Tax.__tablename__} (
            tax_id, business_id, ting_id, tax_name, tax_percentage,
            is_active, created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,NOW(),NOW())
        RETURNING *
        """
        params = [
            data["tax_id"],
            data["business_id"],
            data["ting_id"],
            data["tax_name"],
            data["tax_percentage"],
            data.get("is_active", True),
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def get_all_taxes(business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {Tax.__tablename__}
        WHERE business_id = %s AND ting_id = %s
        ORDER BY created_at DESC
        """
        return postgres_driver_sync.execute_query(sql, [business_id, ting_id], conn=conn)
    
    @staticmethod
    def get_taxes(
        business_id: str,
        ting_id: str,
        search: str = None,
        is_active: str = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        per_page: int = 10,
        conn=None
    ):
        """
        Ambil daftar tax berdasarkan filter, sorting, dan pagination.
        """
        table = "tax"

        # 🧩 Filter dasar
        sql = f"SELECT * FROM {table} WHERE business_id = %s AND ting_id = %s"
        params = [business_id, ting_id]

        # 🔍 Filter is_active
        if is_active is not None:
            sql += " AND is_active = %s"
            params.append(is_active)

        # 🔍 Filter pencarian berdasarkan tax_name
        if search:
            sql += " AND tax_name ILIKE %s"
            params.append(f"%{search}%")

        # 🧭 Sorting
        valid_sort_columns = {"tax_name", "tax_percentage", "is_active", "created_at", "updated_at"}
        if sort_by not in valid_sort_columns:
            sort_by = "created_at"
        sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"
        sql += f" ORDER BY {sort_by} {sort_order}"

        # 📄 Pagination
        offset = (page - 1) * per_page
        sql += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        # 📦 Eksekusi query utama
        taxes = postgres_driver_sync.execute_query(sql, params, conn=conn)

        # 🔢 Hitung total data (untuk pagination)
        count_sql = f"SELECT COUNT(*) as total FROM {table} WHERE business_id = %s AND ting_id = %s"
        count_params = [business_id, ting_id]
        if is_active is not None:
            count_sql += " AND is_active = %s"
            count_params.append(is_active)
        if search:
            count_sql += " AND tax_name ILIKE %s"
            count_params.append(f"%{search}%")

        total_count = postgres_driver_sync.execute_query(count_sql, count_params, conn=conn)[0]["total"]

        return taxes, total_count

    @staticmethod
    def get_by_id(tax_id: str, conn=None):
        sql = f"SELECT * FROM {Tax.__tablename__} WHERE tax_id = %s"
        return postgres_driver_sync.execute_query(sql, [tax_id], conn=conn)
    
    @staticmethod
    def get_by_name(tax_name: str, business_id: str, ting_id: str, conn=None):
        """
        Ambil data tax berdasarkan tax_name, business_id, dan ting_id.
        """
        sql = f"""
        SELECT * FROM tax
        WHERE tax_name = %s AND business_id = %s AND ting_id = %s
        """
        return postgres_driver_sync.execute_query(sql, [tax_name, business_id, ting_id], conn=conn)

    @staticmethod
    def update_tax(tax_id: str, data: dict, conn=None):
        sql = f"""
        UPDATE {Tax.__tablename__}
        SET tax_name = %s,
            tax_percentage = %s,
            is_active = %s,
            updated_at = NOW()
        WHERE tax_id = %s
        RETURNING *
        """
        params = [
            data["tax_name"],
            data["tax_percentage"],
            data["is_active"],
            tax_id,
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def update_tax_partial(tax_id: str, data: dict, conn=None):
        """
        Update data tax secara partial berdasarkan payload 'data'.
        """
        if not data:
            return None  # tidak ada field untuk diupdate

        set_clauses = []
        params = []

        # Loop semua field yang dikirim di payload
        for k, v in data.items():
            # Jika field tax_percentage, pastikan Decimal
            if k == "tax_percentage":
                from decimal import Decimal
                v = Decimal(str(v))
            set_clauses.append(f"{k} = %s")
            params.append(v)

        # Tambahkan tax_id di akhir untuk WHERE clause
        params.append(tax_id)

        sql = f"""
            UPDATE tax
            SET {', '.join(set_clauses)}, updated_at = NOW()
            WHERE tax_id = %s
            RETURNING *
        """

        result = postgres_driver_sync.execute_returning(sql, params, conn=conn)
        return result

    @staticmethod
    def delete_tax(tax_id: str, conn=None):
        sql = f"DELETE FROM {Tax.__tablename__} WHERE tax_id = %s"
        return postgres_driver_sync.execute(sql, [tax_id], conn=conn)
