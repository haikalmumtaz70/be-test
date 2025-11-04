from sqlalchemy import or_
from flask import g
from typing import Tuple, Optional, Dict
from flask_sqlalchemy import SQLAlchemy
from app.models.models import Status, TypeRole
from app.helpers.logger_helpers import json_logger
from http import HTTPStatus
from app.helpers.response_helpers import BaseResponse
from app.middleware.error_handler import NotFoundError
from app.db_drivers import postgres_driver_sync
from app.repositories.status_repo import StatusRepository
import uuid, json

class StatusService:
    @staticmethod
    def get_status_data(filters: dict)-> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            page = filters.get('page', 1)
            per_page = filters.get('per_page', 10)
            search = filters.get('search', None)
            is_active = filters.get('is_active', None)
            sort_by = filters.get('sort_by', 'created_at')
            sort_order = filters.get('sort_order', 'desc')
            
            status, total = StatusRepository.get_statuses(
                business_id=g.business_id,
                ting_id=g.ting_id,
                search=search,
                is_active=is_active,
                sort_by=sort_by,
                sort_order=sort_order,
                page=page,
                per_page=per_page
            )
            
            response_data = {
                "channel": status,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "has_next": total > page * per_page
                }
            }
            
            json_logger.info(f"status fetched successfully for business_id: {g.business_id}, ting_id: {g.ting_id}, retrieved: {len(status)} Status")
            return response_data, None
        
        except NotFoundError:
            json_logger.error(f"Error fetching Status for business_id: {g.business_id}, ting_id: {g.ting_id}", exc_info=True)
            return None, BaseResponse.error(
                code = HTTPStatus.INTERNAL_SERVER_ERROR,
                message = "Error fetching Status",
                error_details = None
            )
    
    @staticmethod
    def create_status_data(payload: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            status_name = payload.get('status_name')
            if not status_name:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message="status name are required",
                    error_details=None
                )
                
            # Ambil dan validasi enum dari payload
            type_value = payload.get('type')

            if isinstance(type_value, str):
                type_value = type_value.upper()

            # Validasi apakah masuk ke enum TypeRole
            if type_value not in [role.value for role in TypeRole]:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message=f"Invalid type '{type_value}', must be one of {[r.value for r in TypeRole]}"
                )

            # Konversi string ke enum (optional, kalau mau pakai TypeRole langsung)
            enum_type = TypeRole(type_value)

            with postgres_driver_sync.transaction() as conn:
                existing = StatusRepository.get_by_name(
                    status_name=str(payload.get('status_name')),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn
                )

                if existing:
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"status_name '{payload.get('status_name')}' already exists"
                    )
                
                status_data = {
                    "status_id": str(uuid.uuid4()),
                    "business_id": g.business_id,
                    "ting_id": g.ting_id,
                    "type": enum_type,  # ✅ sudah divalidasi dan sesuai enum PostgreSQL
                    "status_name": str(payload.get('status_name')),
                    "is_default": bool(payload.get('is_default')),
                    "is_active": bool(payload.get('is_active')),
                }

                
                new_status = StatusRepository.create_status(status_data, conn=conn)
                error = None
                
            json_logger.info(
                f"Status created successfully for business_id: {g.business_id}, ting_id: {g.ting_id}"
            )

            return new_status, error
        
        except NotFoundError as e:
            json_logger.error(
                f"Error create Status for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Status",
                error_details=None
            )
    
    @staticmethod
    def update_status_data(status_id: str, payload: dict ) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            with postgres_driver_sync.transaction() as conn:
                status_by_id = StatusRepository.get_by_id(status_id, conn=conn)
            
            if not status_by_id:
                return None, BaseResponse.error(message="Status not found")
            
            type_value = payload.get('type')

            if isinstance(type_value, str):
                type_value = type_value.upper()

            # Validasi apakah masuk ke enum TypeRole
            if type_value not in [role.value for role in TypeRole]:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message=f"Invalid type '{type_value}', must be one of {[r.value for r in TypeRole]}"
                )

            # Konversi string ke enum (optional, kalau mau pakai TypeRole langsung)
            enum_type = TypeRole(type_value)
            
            with postgres_driver_sync.transaction() as conn:
                existing = StatusRepository.get_by_name(
                    status_name=str(payload.get('status_name')),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn
                )

                if existing and existing[0]["status_id"] != uuid.UUID(status_id):
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"status_name '{payload.get('status_name')}' already exists"
                    )
                
                status_data = {
                    "type": enum_type,  # ✅ sudah divalidasi dan sesuai enum PostgreSQL
                    "status_name": str(payload.get('status_name')),
                    "is_default": bool(payload.get('is_default')),
                    "is_active": bool(payload.get('is_active')),
                }
                
                updated_channel = StatusRepository.update_status_partial(status_id, status_data, conn=conn)
                
            json_logger.info(f"STatus updated successfully for status_id: {status_id}, business_id: {g.business_id}, ting_id: {g.ting_id}")

            return updated_channel, None
                
        except NotFoundError:
            json_logger.error(
                f"Error create Status for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Status",
                error_details=None
            )
            
    @staticmethod
    def delete_status_data(status_id: str) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            with postgres_driver_sync.transaction() as conn:
                status_by_id = StatusRepository.get_by_id(status_id, conn=conn)
            
            if not status_by_id:
                return None, BaseResponse.error(message="Status not found")
            
            with postgres_driver_sync.transaction() as conn:
                StatusRepository.delete_status(status_id, conn=conn)
            
            json_logger.info(f"STatus updated successfully for status_id: {status_id}, business_id: {g.business_id}, ting_id: {g.ting_id}")

            response_status = {
                "message": "Delete Status Success",
                "status_id": status_id
            }
            
            return response_status, None
        except NotFoundError:
            json_logger.error(
                f"Error create Status for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Status",
                error_details=None
            )
         
    