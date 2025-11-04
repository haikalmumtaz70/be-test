from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from app.helpers.response_helpers import BaseResponse
from app.services.status_service import StatusService
from app.helpers.jwt_helpers import jwt_required
# from app.middleware.check_permission import validate_permission
from app.middleware.security import secure
from pydantic import ValidationError
from app.middleware.error_handler import NotFoundError
from app.helpers.logger_helpers import json_logger
from app.schemas.status_schema import StatusCreateSchema, StatusFilterSchema, StatusUpdateSchema

status_bp = Blueprint('status_bp', __name__)

@status_bp.route('/setting-status', methods=['GET'])
@jwt_required()
def get_status():
    try:
        filters = StatusFilterSchema(**request.args.to_dict())
      
        result, error = StatusService.get_status_data(filters.model_dump(exclude_unset=True))
        
        if error:
            return error
        
        return BaseResponse.success(data=result, message="Status fetch successfully", code=HTTPStatus.OK)
    except NotFoundError:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )

@status_bp.route('/setting-status', methods=['POST'])
@jwt_required()
def create_status():
    try:
        payload = request.get_json()
        if not payload:
            return BaseResponse.error(
            code=HTTPStatus.BAD_REQUEST,
            message="Missing JSON payload",
            error_details=None
            )
            
        validated_payload = StatusCreateSchema(**payload)
        
        new_data, error = StatusService.create_status_data(validated_payload.model_dump())
        
        if error:
            return error
        
        return BaseResponse.success(data=new_data, message="status created successfully", code=HTTPStatus.CREATED)
    except NotFoundError as e:
        json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
        return None, BaseResponse.error(
            code = HTTPStatus.INTERNAL_SERVER_ERROR,
            message = "Error fetching Payment Channel",
            error_details = None
        )
        
@status_bp.route('/setting-status/<uuid:status_id>', methods=['PATCH'])
@jwt_required()
def update_status(status_id):
    try:
        payload = request.get_json()
        
        if not status_id and not payload:
            return BaseResponse.error(
            code=HTTPStatus.BAD_REQUEST,
            message="Missing status_id or JSON payload",
            error_details=None
            )
        
        validated_payload = StatusUpdateSchema(**payload)
        
        update_data, error = StatusService.update_status_data(str(status_id), validated_payload.model_dump())
        
        if error:
            return error
        
        if not update_data:
            return BaseResponse.error(
                code=HTTPStatus.NOT_FOUND,
                message="Status not found or not updated"
            )

        return BaseResponse.success(
            data=update_data, 
            message="Status updated successfully", 
            code=HTTPStatus.OK
        )
    
    except NotFoundError as e:
        json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
        return None, BaseResponse.error(
            code = HTTPStatus.INTERNAL_SERVER_ERROR,
            message = "Error fetching Payment Channel",
            error_details = None
        )
        
@status_bp.route('/setting-status/<uuid:status_id>', methods=['DELETE'])
@jwt_required()
def delete_status(status_id):
    try:
        
        if not status_id:
            return None, BaseResponse.error(message="status_id is not required")
        
        update_data, error = StatusService.delete_status_data(str(status_id))
        
        if error:
            return error
        
        if not update_data:
            return BaseResponse.error(
                code=HTTPStatus.NOT_FOUND,
                message="Status not found or not updated"
            )

        return BaseResponse.success(
            data=update_data, 
            message="Status updated successfully", 
            code=HTTPStatus.OK
        )
    except NotFoundError as e:
        json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
        return None, BaseResponse.error(
            code = HTTPStatus.INTERNAL_SERVER_ERROR,
            message = "Error fetching Payment Channel",
            error_details = None
        )