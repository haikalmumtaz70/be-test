from app.db_drivers import postgres_driver_sync
from app.models.models import PaymentChannel

class PaymentChannelRepository:
    @staticmethod
    def create_channel(data: dict, conn=None):
        sql = f"""
        INSERT INTO {PaymentChannel.__tablename__} (
            channel_id, business_id, ting_id, channel_name,
            is_cash, is_payment_gateway, key, payment_method,
            notes, image, is_active, created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
        RETURNING *
        """
        params = [
            data["channel_id"],
            data["business_id"],
            data["ting_id"],
            data["channel_name"],
            data.get("is_cash", False),
            data.get("is_payment_gateway", False),
            data.get("key"),
            data.get("payment_method"),
            data.get("notes"),
            data.get("image"),
            data.get("is_active", True),
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def get_channels(business_id: str, ting_id: str, search: str = None, 
                     is_active: bool = None, sort_by: str = "created_at", 
                     sort_order: str = "desc", page: int = 1, per_page: int = 10, conn=None):
        # Filter dasar
        sql = f"SELECT * FROM {PaymentChannel.__tablename__} WHERE business_id = %s AND ting_id = %s"
        params = [business_id, ting_id]

        # Filter is_active
        if is_active is not None:
            sql += " AND is_active = %s"
            params.append(is_active)

        # Filter search
        if search:
            sql += " AND channel_name ILIKE %s"
            params.append(f"%{search}%")

        # Sorting
        valid_sort_columns = {"channel_name", "is_cash", "created_at", "updated_at"}
        if sort_by not in valid_sort_columns:
            sort_by = "created_at"
        sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"
        sql += f" ORDER BY {sort_by} {sort_order}"

        # Pagination
        offset = (page - 1) * per_page
        sql += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        channels = postgres_driver_sync.execute_query(sql, params, conn=conn)

        # Total count untuk pagination
        count_sql = f"SELECT COUNT(*) as total FROM {PaymentChannel.__tablename__} WHERE business_id = %s AND ting_id = %s"
        count_params = [business_id, ting_id]
        if is_active is not None:
            count_sql += " AND is_active = %s"
            count_params.append(is_active)
        if search:
            count_sql += " AND channel_name ILIKE %s"
            count_params.append(f"%{search}%")
        total_count = postgres_driver_sync.execute_query(count_sql, count_params, conn=conn)[0]['total']

        return channels, total_count

    @staticmethod
    def get_by_id(channel_id: str, conn=None):
        sql = f"SELECT * FROM {PaymentChannel.__tablename__} WHERE channel_id = %s"
        return postgres_driver_sync.execute_query(sql, [channel_id], conn=conn)

    @staticmethod
    def get_by_name(channel_name: str, business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {PaymentChannel.__tablename__}
        WHERE channel_name = %s AND business_id = %s AND ting_id = %s
        """
        return postgres_driver_sync.execute_query(sql, [channel_name, business_id, ting_id], conn=conn)
    
    @staticmethod
    def update_channel_partial(channel_id: str, data: dict, conn=None):
        set_clauses = []
        params = []

        for k, v in data.items():
            set_clauses.append(f"{k} = %s")
            params.append(v)

        params.append(channel_id)

        sql = f"""
            UPDATE {PaymentChannel.__tablename__}
            SET {', '.join(set_clauses)}, updated_at = NOW()
            WHERE channel_id = %s
            RETURNING *
        """

        result = postgres_driver_sync.execute_returning(sql, params, conn=conn)

        # result bisa berupa list of dict → ambil yang pertama
        return result[0] if result and isinstance(result, list) else result



    @staticmethod
    def delete_channel(channel_id: str, conn=None):
        sql = f"DELETE FROM {PaymentChannel.__tablename__} WHERE channel_id = %s"
        return postgres_driver_sync.execute(sql, [channel_id], conn=conn)
