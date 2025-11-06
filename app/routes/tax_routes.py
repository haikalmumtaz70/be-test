from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from app.helpers.response_helpers import BaseResponse
from app.services.tax_service import TaxService
from app.helpers.jwt_helpers import jwt_required

# from app.middleware.check_permission import validate_permission
from app.middleware.security import secure
from pydantic import ValidationError
from app.middleware.error_handler import NotFoundError
from app.helpers.logger_helpers import json_logger
from app.schemas.tax_schema import TaxCreateSchema, TaxUpdateSchema, TaxFilterSchema

tax_bp = Blueprint("tax_bp", __name__)

@tax_bp.route("/setting-tax", methods=["GET"])
@jwt_required()
def get_data():
    try:
        filters = TaxFilterSchema(**request.args.to_dict())
      
        result, error = TaxService.get_data_tax(filters.model_dump(exclude_unset=True))
        
        if error:
            return error
        
        return BaseResponse.success(data=result, message="Tax fetch successfully", code=HTTPStatus.OK)
    except NotFoundError as e:
        json_logger.error(
            f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}",
            exc_info=True,
        )
        return None, BaseResponse.error(
            code=HTTPStatus.INTERNAL_SERVER_ERROR,
            message="Error fetching Payment Channel",
            error_details=None,
        )

@tax_bp.route("/setting-tax", methods=["POST"])
@jwt_required()
def create_data():
    try:
        payload = request.get_json()
        if not payload:
            return BaseResponse.error(
                code=HTTPStatus.BAD_REQUEST,
                message="Missing JSON payload",
                error_details=None,
            )

        validated_payload = TaxCreateSchema(**payload)

        new_data, error = TaxService.create_data_tax(validated_payload.model_dump())

        if error:
            return error

        return BaseResponse.success(
            data=new_data, message="Tax created successfully", code=HTTPStatus.CREATED
        )
    except NotFoundError as e:
        json_logger.error(
            f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}",
            exc_info=True,
        )
        return None, BaseResponse.error(
            code=HTTPStatus.INTERNAL_SERVER_ERROR,
            message="Error fetching Payment Channel",
            error_details=None,
        )

@tax_bp.route("/setting-tax/<uuid:tax_id>", methods=["PATCH"])
@jwt_required()
def update_data(tax_id):
    try:
        payload = request.get_json()
        
        if not tax_id and not payload:
            return BaseResponse.error(
            code=HTTPStatus.BAD_REQUEST,
            message="Missing tax_id or JSON payload",
            error_details=None
            )
        
        validated_payload = TaxUpdateSchema(**payload)
        
        update_data, error = TaxService.update_data_tax(str(tax_id), validated_payload.model_dump())
        
        if error:
            return error
        
        if not update_data:
            return BaseResponse.error(
                code=HTTPStatus.NOT_FOUND,
                message="Tax not found or not updated"
            )

        return BaseResponse.success(
            data=update_data, 
            message="Tax updated successfully", 
            code=HTTPStatus.OK
        )
    except NotFoundError as e:
        json_logger.error(
            f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}",
            exc_info=True,
        )
        return None, BaseResponse.error(
            code=HTTPStatus.INTERNAL_SERVER_ERROR,
            message="Error fetching Payment Channel",
            error_details=None,
        )

