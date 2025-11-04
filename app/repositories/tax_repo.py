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
    def get_by_id(tax_id: str, conn=None):
        sql = f"SELECT * FROM {Tax.__tablename__} WHERE tax_id = %s"
        return postgres_driver_sync.execute_query(sql, [tax_id], conn=conn)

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
    def delete_tax(tax_id: str, conn=None):
        sql = f"DELETE FROM {Tax.__tablename__} WHERE tax_id = %s"
        return postgres_driver_sync.execute(sql, [tax_id], conn=conn)
