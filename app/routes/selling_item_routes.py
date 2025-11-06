from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from app.helpers.response_helpers import BaseResponse
from app.services.selling_item_service import SellingItemService
from app.helpers.jwt_helpers import jwt_required
# from app.middleware.check_permission import validate_permission
from app.middleware.security import secure
from pydantic import ValidationError
from app.middleware.error_handler import NotFoundError
from app.helpers.logger_helpers import json_logger
from app.schemas.selling_item_schema import SellingItemCreateSchema, SellingItemFilterSchema, SellingItemUpdateSchema

selling_bp = Blueprint('selling_bp', __name__)

@selling_bp.route('/setting-selling-item', methods=['GET'])
@jwt_required()
def get_selling_item():
    try:
        filters = SellingItemFilterSchema(**request.args.to_dict())
      
        result, error = SellingItemService.get_selling_item_data(filters.model_dump(exclude_unset=True))
        
        if error:
            return error
        
        return BaseResponse.success(data=result, message="Tax fetch successfully", code=HTTPStatus.OK)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching selling item for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching selling item",
          error_details = None
      )
      
@selling_bp.route('/setting-selling-item/<uuid:selling_item_id>/detail', methods=['GET'])
@jwt_required()
def get_selling_item_by_id(selling_item_id):
    try:
        #  = SellingItemFilterSchema(**request.args.to_dict())
      
        result, error = SellingItemService.get_selling_item_by_id(str(selling_item_id))
        
        if error:
            return error
        
        return BaseResponse.success(data=result, message="Tax fetch successfully", code=HTTPStatus.OK)
    except NotFoundError as e:
      json_logger.error(f"Error fetching selling item for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching selling item",
          error_details = None
      )
    
@selling_bp.route('/setting-selling-item', methods=['POST'])
@jwt_required()
def create_selling_item():
    try:
        payload = request.get_json()
        if not payload:
            return BaseResponse.error(
            code=HTTPStatus.BAD_REQUEST,
            message="Missing JSON payload",
            error_details=None
            )
            
        validated_payload = SellingItemCreateSchema(**payload)
        
        new_data, error = SellingItemService.create_selling_item_data(validated_payload.model_dump())
        
        if error:
            return error
        
        return BaseResponse.success(data=new_data, message="Selling item created successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching selling item for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching selling item",
          error_details = None
      )
      
@selling_bp.route('/setting-selling-item/<uuid:selling_item_id>', methods=['PATCH'])
@jwt_required()
def update_selling_item(selling_item_id):
    try:
        payload = request.get_json()
        if not payload:
            return BaseResponse.error(
            code=HTTPStatus.BAD_REQUEST,
            message="Missing JSON payload",
            error_details=None
            )
        
        new_data, error = SellingItemService.update_selling_item_data(selling_item_id, payload)
        
        if error:
            return error
        
        return BaseResponse.success(data=new_data, message="Selling item created successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching selling item for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching selling item",
          error_details = None
      )