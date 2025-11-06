from sqlalchemy import or_
from flask import g
from typing import Tuple, Optional, Dict
from flask_sqlalchemy import SQLAlchemy
from app.models.models import SellingItem
from app.helpers.logger_helpers import json_logger
from app.helpers.service_client import MasterServiceClient
from http import HTTPStatus
from app.helpers.response_helpers import BaseResponse
from app.middleware.error_handler import NotFoundError
from app.db_drivers import postgres_driver_sync
from app.repositories.selling_item_repo import SellingItemRepository
import uuid, json
from decimal import Decimal

class SellingItemService:
    @staticmethod
    def get_selling_item_data(filters: dict) -> Tuple[Optional[Dict], Optional[Dict]] :
        try:
            page = filters.get("page", 1)
            per_page = filters.get("per_page", 10)
            search = filters.get("search", None)
            sort_by = filters.get("sort_by", "created_at")
            sort_order = filters.get("sort_order", "desc")
            
            selling_item, total = SellingItemRepository.get_selling_items(
                business_id=g.business_id,
                ting_id=g.ting_id,
                search=search,
                sort_by=sort_by,
                sort_order=sort_order,
                page=page,
                per_page=per_page,
            )
            
            item_ids = [str(item["item_id"]) for item in selling_item if item.get("item_id")]
            
            master_items_data = {}
            if item_ids:
                master_response = MasterServiceClient.get_item_data_batch(item_ids)
                if isinstance(master_response, dict) and "data" in master_response:
                    master_items_data = {
                        item["item_id"]: item for item in master_response["data"]
                    }
            
            enriched_items = []
            for item in selling_item:
                item_id = str(item["item_id"])

                # Konversi selling_price ke float
                selling_price = item.get("selling_price")
                try:
                    selling_price = float(selling_price or 0)
                except (ValueError, TypeError):
                    selling_price = 0.0
                
                # Ambil master detail (jika ada)
                master_data = master_items_data.get(item_id)
                master_detail = None
                if master_data:
                    master_detail = {
                        "sku_code": master_data.get("sku_code"),
                        "description": master_data.get("description"),
                        "barcode_number": master_data.get("barcode_number"),
                        "tags": [t.get("tag_name") for t in master_data.get("tags", [])],
                        "custom": {
                            c.get("field_name"): c.get("value")
                            for c in master_data.get("custom", [])
                            if c.get("field_name") and c.get("value")
                        },
                    }
                    
                enriched_items.append({
                    "item_id": item_id,
                    "item_name": item.get("item_name"),
                    "unit": item.get("unit"),
                    "selling_price": selling_price,
                    "detail": master_detail,
                })
            
            response = {
                "items": enriched_items,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "has_next": total > page * per_page,
                },
            }

            return response, None
            
        except NotFoundError as e:
            json_logger.error(
                f"Error create Selling Item for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True,
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Selling Item",
                error_details=None,
            )
            
    @staticmethod
    def get_selling_item_by_id(selling_item_id: str) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            # Ambil selling item dari repository
            selling_item = SellingItemRepository.get_by_id(
                business_id=g.business_id,
                ting_id=g.ting_id,
                selling_item_id=selling_item_id
            )

            if not selling_item:
                return None, BaseResponse.error(
                    code=HTTPStatus.NOT_FOUND,
                    message="Selling item not found",
                    error_details=None,
                )

            # Ambil item_id dari selling item untuk query master service
            item_id = str(selling_item.get("item_id"))
            master_detail = None

            if item_id:
                master_response = MasterServiceClient.get_item_data_by_id(item_id)
                
                if isinstance(master_response, dict) and "data" in master_response:
                    data = master_response["data"]
                    master_detail = {
                        "sku_code": data.get("sku_code"),
                        "description": data.get("description"),
                        "barcode_number": data.get("barcode_number"),
                        "tags": [t.get("tag_name") for t in data.get("tags", [])],
                        "custom": {
                            c.get("field_name"): c.get("value")
                            for c in data.get("custom", [])
                            if c.get("field_name") and c.get("value")
                        },
                    }

            # Konversi selling_price ke float
            selling_price = selling_item.get("selling_price")
            try:
                selling_price = float(selling_price or 0)
            except (ValueError, TypeError):
                selling_price = 0.0

            response = {
                "item_id": str(selling_item.get("item_id")),
                "item_name": selling_item.get("item_name"),
                "unit": selling_item.get("unit"),
                "selling_price": selling_price,
                "detail": master_detail,
            }

            return response, None

        except NotFoundError as e:
            json_logger.error(
                f"Error get Selling Item by ID for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True,
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error fetching Selling Item",
                error_details=None,
            )
        
    
    @staticmethod
    def create_selling_item_data(payload: dict) -> Tuple[Optional[Dict], Optional[Dict]] :
        item_uuid = str(uuid.uuid4())
        master_item_created = False  # penanda step1 sukses agar bisa dikompensasi
        selling_item_created = False

        try:
            # ✅ Validasi input
            if not payload.get('item_name'):
                return None, BaseResponse.error(message="item name required")

            # STEP 1: Create item di Master Service
            item_data = {
                "item_id": item_uuid,
                "item_name": payload.get("item_name"),
                "sku_code": payload.get("sku_code"),
                "unit": payload.get("unit"),
                "description": payload.get('description'),
                "barcode_number": payload.get("barcode_number"),
                "photo_url": payload.get("photo") or payload.get("photo_url") or "",
                "tags": payload.get("tags"),
                "custom": payload.get("custom"),
            }

            post_master = MasterServiceClient.create_item_data(item_data)
            if not post_master:
                return None, BaseResponse.error(message="Failed to add item in Master Service")

            master_item_created = True  # Step 1 sukses

            # STEP 2: Simpan Selling Item di database
            with postgres_driver_sync.transaction() as conn:
                data_selling_item = {
                    "selling_item_id": str(uuid.uuid4()),
                    "business_id": g.business_id,
                    "ting_id": g.ting_id,
                    "item_id": item_uuid,
                    "item_name": payload.get('item_name'),
                    "unit": payload.get('unit'),
                    "selling_price": Decimal(payload.get('selling_price')),
                }

                new_selling_item = SellingItemRepository.create_item(data_selling_item, conn=conn)
                selling_item_created = True  # Step 2 sukses

            # ✅ STEP 3: Commit sukses
            json_logger.info(f"Successfully created Selling Item for business_id: {g.business_id}")

            response = {
                "item_name": new_selling_item["item_name"],
                "unit": new_selling_item["unit"],
                "selling_price": float(new_selling_item["selling_price"]),
            }
            return response, None

        except Exception as e:
            json_logger.error(f"Error in SellingItemSaga: {str(e)}", exc_info=True)

            # 🧩 COMPENSATING ACTIONS
            if selling_item_created:
                # rollback selling item
                with postgres_driver_sync.transaction() as conn:
                    SellingItemRepository.delete_item(item_uuid, conn=conn)
                json_logger.warning(f"Rollback: deleted SellingItem {item_uuid}")

            if master_item_created:
                # rollback master service
                MasterServiceClient.delete_item_data(item_uuid)
                json_logger.warning(f"Rollback: deleted item from MasterService {item_uuid}")

            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Failed to create Selling Item (rollback executed)",
                error_details=str(e),
            )
            
    @staticmethod
    def update_selling_item_data(selling_item_id, payload: dict) -> Tuple[Optional[Dict], Optional[Dict]] :
        master_update = False
        selling_item_update = False
        
        try:
            old_selling_item = SellingItemRepository.get_by_id(selling_item_id, g.business_id, g.ting_id)
            if not old_selling_item:
                return None, BaseResponse.error(message="Selling item not found")
            
            item_id = str(old_selling_item.get('item_id'))
            print("ITEM_ID", item_id)
            old_master_item = MasterServiceClient.get_item_data_by_id(item_id)
            if not old_master_item:
                return None, BaseResponse.error(message="Item not found in Master Service")
            
            master_payload = {
                "item_name": payload.get("item_name", old_master_item.get('item_name')),
                "sku_code": payload.get("sku_code", old_master_item.get('sku_code')),
                "unit": payload.get("unit", old_master_item.get('unit')),
                "description": payload.get("description", old_master_item.get('description')),
                "barcode_number": payload.get("barcode_number", old_master_item.get('barcode_number')),
                "photo_url": payload.get("photo_url", old_master_item.get('photo_url')),
                "tags": payload.get("tags", old_master_item.get('tags')),
                "custom": payload.get("custom", old_master_item.get('custom')),
            }
            
            post_master = MasterServiceClient.update_data_item(item_id, master_payload)
            if not post_master :
                return None, BaseResponse.error(message="Failed to update item in Master Service")
            
            master_update = True
            
            with postgres_driver_sync.transaction() as conn:
                updated_data = {
                    "item_name": payload.get("item_name", old_selling_item["item_name"]),
                    "unit": payload.get("unit", old_selling_item["unit"]),
                    "selling_price": Decimal(
                        payload.get("selling_price", old_selling_item["selling_price"])
                    ),
                }
                
                updated_item = SellingItemRepository.update_item(selling_item_id, updated_data, g.business_id, g.ting_id, conn=conn)
                selling_item_update = True
                
                json_logger.info(f"Successfully updated Selling Item {item_id} for business_id: {g.business_id}")
                
                response = {
                    "item_name": updated_item["item_name"],
                    "unit": updated_item["unit"],
                    "selling_price": float(updated_item["selling_price"]),
                }
                return response, None
            
        except NotFoundError as e:
            json_logger.error(f"Error in update SellingItemSaga: {str(e)}", exc_info=True)

            # 🧩 COMPENSATING ACTIONS
            if selling_item_update:
                with postgres_driver_sync.transaction() as conn:
                    SellingItemRepository.update_item(item_id, old_selling_item, conn=conn)
                json_logger.warning(f"Rollback DB: reverted SellingItem {item_id} to old data")

            if master_update:
                MasterServiceClient.update_data_item(item_id, old_master_item)
                json_logger.warning(f"Rollback MasterService: reverted item {item_id} to old data")

            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Failed to update Selling Item (rollback executed)",
                error_details=str(e),
            )