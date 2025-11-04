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
from app.repositories.tax_repo import TaxRepository
import uuid, json
from decimal import Decimal


class TaxService:
    @staticmethod
    def get_data_tax(filters: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            page = filters.get("page", 1)
            per_page = filters.get("per_page", 10)
            search = filters.get("search", None)
            is_active = filters.get("is_active", None)
            sort_by = filters.get("sort_by", "created_at")
            sort_order = filters.get("sort_order", "desc")

            tax, total = TaxRepository.get_taxes(
                business_id=g.business_id,
                ting_id=g.ting_id,
                search=search,
                is_active=is_active,
                sort_by=sort_by,
                sort_order=sort_order,
                page=page,
                per_page=per_page,
            )

            tax_response = [
                {
                    "tax_name": tax_list["tax_name"],
                    "tax_percentage": float(
                        tax_list["tax_percentage"]
                    ),  # <== ubah Decimal ke float
                    "is_active": tax_list["is_active"],
                }
                for tax_list in tax
            ]

            response_data = {
                "tax": tax_response,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "has_next": total > page * per_page,
                },
            }

            json_logger.info(
                f"tax fetched successfully for business_id: {g.business_id}, ting_id: {g.ting_id}, retrieved: {len(tax)} Tax"
            )
            return response_data, None

        except NotFoundError:
            json_logger.error(
                f"Error fetching Tax for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True,
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error fetching Tax",
                error_details=None,
            )

    @staticmethod
    def create_data_tax(payload: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            tax_name = payload.get("tax_name")
            if not tax_name:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message="status name are required",
                    error_details=None,
                )

            with postgres_driver_sync.transaction() as conn:
                existing = TaxRepository.get_by_name(
                    tax_name=str(payload.get("tax_name")),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn,
                )

                if existing:
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"tax_name '{payload.get('tax_name')}' already exists",
                    )

                tax_data = {
                    "tax_id": str(uuid.uuid4()),
                    "business_id": g.business_id,
                    "ting_id": g.ting_id,
                    "tax_name": str(payload.get("tax_name")),
                    "tax_percentage": Decimal((payload.get("tax_percentage"))),
                    "is_active": bool(payload.get("is_active")),
                }

                new_tax = TaxRepository.create_tax(tax_data, conn=conn)
                error = None

            json_logger.info(
                f"Tax created successfully for business_id: {g.business_id}, ting_id: {g.ting_id}"
            )

            response = {
                "tax_name": new_tax["tax_name"],
                "tax_percentage": float(
                    new_tax["tax_percentage"]
                ),  # <== ubah Decimal ke float
                "is_active": new_tax["is_active"],
            }

            return response, error

        except NotFoundError as e:
            json_logger.error(
                f"Error create Tax for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True,
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Tax",
                error_details=None,
            )
            
    @staticmethod
    def update_data_tax(tax_id: str, payload: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            with postgres_driver_sync.transaction() as conn:
                tax_by_id = TaxRepository.get_by_id(tax_id, conn=conn)
            
            if not tax_by_id:
                return None, BaseResponse.error(message="Status not found")
            
            with postgres_driver_sync.transaction() as conn:
                existing = TaxRepository.get_by_name(
                    tax_name=str(payload.get("tax_name")),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn,
                )
                
                if existing and existing[0]["tax_id"] != uuid.UUID(tax_id):
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"tax_name '{payload.get('tax_name')}' already exists"
                    )
                
                tax_data = {
                    "tax_name": str(payload.get("tax_name")),
                    "tax_percentage": Decimal((payload.get("tax_percentage"))),
                    "is_active": bool(payload.get("is_active")),
                }
                
                updated_tax = TaxRepository.update_tax_partial(tax_id, tax_data, conn=conn)
                error = None
                
            json_logger.info(
                f"Tax created successfully for business_id: {g.business_id}, ting_id: {g.ting_id}"
            )

            response = {
                "tax_name": updated_tax["tax_name"],
                "tax_percentage": float(
                    updated_tax["tax_percentage"]
                ),  # <== ubah Decimal ke float
                "is_active": updated_tax["is_active"],
            }

            return response, error
        except NotFoundError as e:
            json_logger.error(
                f"Error create Tax for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True,
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Tax",
                error_details=None,
            )