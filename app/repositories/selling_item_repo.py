from app.db_drivers import postgres_driver_sync
from app.models.models import SellingItem

class SellingItemRepository:
    @staticmethod
    def create_item(data: dict, conn=None):
        sql = f"""
        INSERT INTO {SellingItem.__tablename__} (
            selling_item_id, business_id, ting_id,
            item_id, item_name, unit, selling_price,
            created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
        RETURNING *
        """
        params = [
            data["selling_item_id"],
            data["business_id"],
            data["ting_id"],
            data["item_id"],
            data["item_name"],
            data["unit"],
            data["selling_price"],
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def get_all_items(business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {SellingItem.__tablename__}
        WHERE business_id = %s AND ting_id = %s
        ORDER BY created_at DESC
        """
        return postgres_driver_sync.execute_query(sql, [business_id, ting_id], conn=conn)

    @staticmethod
    def get_selling_items(
        business_id: str,
        ting_id: str,
        search: str = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        per_page: int = 10,
        conn=None
    ):
        """
        Ambil daftar selling_item berdasarkan filter, sorting, dan pagination.
        """

        table = SellingItem.__tablename__

        # 🧩 Filter dasar
        sql = f"""
        SELECT * FROM {table}
        WHERE business_id = %s AND ting_id = %s
        """
        params = [business_id, ting_id]

        # 🔍 Filter pencarian berdasarkan item_name
        if search:
            sql += " AND item_name ILIKE %s"
            params.append(f"%{search}%")

        # 🧭 Sorting
        valid_sort_columns = {"item_name", "unit", "selling_price", "created_at", "updated_at"}
        if sort_by not in valid_sort_columns:
            sort_by = "created_at"
        sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"
        sql += f" ORDER BY {sort_by} {sort_order}"

        # 📄 Pagination
        offset = (page - 1) * per_page
        sql += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        # 📦 Eksekusi query utama
        selling_items = postgres_driver_sync.execute_query(sql, params, conn=conn)

        # 🔢 Hitung total data (untuk pagination)
        count_sql = f"""
        SELECT COUNT(*) as total
        FROM {table}
        WHERE business_id = %s AND ting_id = %s
        """
        count_params = [business_id, ting_id]

        if search:
            count_sql += " AND item_name ILIKE %s"
            count_params.append(f"%{search}%")

        total_count = postgres_driver_sync.execute_query(count_sql, count_params, conn=conn)[0]["total"]

        return selling_items, total_count
    
    @staticmethod
    def get_by_id(selling_item_id: str, business_id: str, ting_id: str, conn=None):
        sql = f"""
            SELECT *
            FROM {SellingItem.__tablename__}
            WHERE selling_item_id = %s AND business_id = %s AND ting_id = %s
        """
        params = [selling_item_id, business_id, ting_id]
        result = postgres_driver_sync.execute_query(sql, params, conn=conn)
        
        if result:
            return result[0]  # Ambil baris pertama jika ada
        return None

    @staticmethod
    def update_item(selling_item_id: str, data: dict, business_id: str, ting_id: str, conn=None):
        sql = f"""
        UPDATE {SellingItem.__tablename__}
        SET 
            item_name = %s,
            unit = %s,
            selling_price = %s,
            updated_at = NOW()
        WHERE 
            selling_item_id = %s
            AND business_id = %s
            AND ting_id = %s
        RETURNING *
        """
        params = [
            data["item_name"],
            data["unit"],
            data["selling_price"],
            selling_item_id,
            business_id,
            ting_id,
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)


    @staticmethod
    def delete_item(selling_item_id: str, conn=None):
        sql = f"DELETE FROM {SellingItem.__tablename__} WHERE selling_item_id = %s"
        return postgres_driver_sync.execute(sql, [selling_item_id], conn=conn)
