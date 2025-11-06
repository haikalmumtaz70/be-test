from app.db_drivers import postgres_driver_sync
from app.models.models import WarehouseSetting

class WarehouseSettingRepository:
    @staticmethod
    def create_setting(data: dict, conn=None):
        sql = f"""
        INSERT INTO {WarehouseSetting.__tablename__} (
            warehouse_setting_id, business_id, ting_id, warehouse_id,
            order_priority, created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,NOW(),NOW())
        RETURNING *
        """
        params = [
            data["warehouse_setting_id"],
            data["business_id"],
            data["ting_id"],
            data["warehouse_id"],
            data["order_priority"],
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def get_all_settings(business_id: str, ting_id: str, conn=None):
        sql = f"""
        SELECT * FROM {WarehouseSetting.__tablename__}
        WHERE business_id = %s AND ting_id = %s
        ORDER BY order_priority ASC
        """
        return postgres_driver_sync.execute_query(sql, [business_id, ting_id], conn=conn)

    @staticmethod
    def get_by_id(setting_id: str, conn=None):
        sql = f"SELECT * FROM {WarehouseSetting.__tablename__} WHERE warehouse_setting_id = %s"
        return postgres_driver_sync.execute_query(sql, [setting_id], conn=conn)

    @staticmethod
    def update_setting(setting_id: str, data: dict, conn=None):
        sql = f"""
        UPDATE {WarehouseSetting.__tablename__}
        SET warehouse_id = %s,
            order_priority = %s,
            updated_at = NOW()
        WHERE warehouse_setting_id = %s
        RETURNING *
        """
        params = [
            data["warehouse_id"],
            data["order_priority"],
            setting_id,
        ]
        return postgres_driver_sync.execute_returning(sql, params, conn=conn)

    @staticmethod
    def delete_setting(setting_id: str, conn=None):
        sql = f"DELETE FROM {WarehouseSetting.__tablename__} WHERE warehouse_setting_id = %s"
        return postgres_driver_sync.execute(sql, [setting_id], conn=conn)
