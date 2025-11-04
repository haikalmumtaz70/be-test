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
    def get_by_id(selling_item_id: str, conn=None):
        sql = f"SELECT * FROM {SellingItem.__tablename__} WHERE selling_item_id = %s"
        return postgres_driver_sync.execute_query(sql, [selling_item_id], conn=conn)

    @staticmethod
    def update_item(selling_item_id: str, data: dict, conn=None):
        sql = f"""
        UPDATE {SellingItem.__tablename__}
        SET item_name = %s,
            unit = %s,
            selling_price = %s,
            updated_at = NOW()
        WHERE selling_item_id = %s
        RETURNING *
        """
        params = [
            data["item_name"],
            data["unit"],
            data["selling_price"],
            selling_item_id,
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def delete_item(selling_item_id: str, conn=None):
        sql = f"DELETE FROM {SellingItem.__tablename__} WHERE selling_item_id = %s"
        return postgres_driver_sync.execute(sql, [selling_item_id], conn=conn)
