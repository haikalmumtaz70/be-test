from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from app.helpers.response_helpers import BaseResponse
from app.services.payment_channel_service import PaymentChannelService
from app.helpers.jwt_helpers import jwt_required
# from app.middleware.check_permission import validate_permission
from app.middleware.security import secure
from pydantic import ValidationError
from app.middleware.error_handler import NotFoundError
from app.helpers.logger_helpers import json_logger
from app.schemas.payment_channel_schema import PaymentChannelCreateSchemaGeneral, PaymentChannelCreateSchemaGateway, PaymentChannelFilterSchema, PaymentChannelUpdateSchemaGeneral, PaymentChannelUpdateSchemaGateway, PaymentChannelUpdateSchemaStatus

channel_bp = Blueprint('channel_bp', __name__)

@channel_bp.route('/setting-payment-channel', methods=['GET'])
@jwt_required()
def get_payment_channel():
    try:
      filters = PaymentChannelFilterSchema(**request.args.to_dict())
      
      result, error = PaymentChannelService.get_payment_channel_data(filters.model_dump(exclude_unset=True))
      
      if error:
        return error
      
      return BaseResponse.success(data=result, message="channel created successfully", code=HTTPStatus.OK)
    
    except NotFoundError:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )

@channel_bp.route('/setting-payment-channel/gateway', methods=['POST'])
# @secure()
@jwt_required()
def create_payment_channel_gateway():
    try:
      payload = request.get_json()
      if not payload:
        return BaseResponse.error(
          code=HTTPStatus.BAD_REQUEST,
          message="Missing JSON payload",
          error_details=None
        )
        
      validated_payload = PaymentChannelCreateSchemaGateway(**payload)
      
      new_data, error = PaymentChannelService.create_payment_channel_data(validated_payload.model_dump())
      
      if error:
        return error
      
      return BaseResponse.success(data=new_data, message="channel created successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )
      
@channel_bp.route('/setting-payment-channel/general', methods=['POST'])
# @secure()
@jwt_required()
def create_payment_channel_general():
    try:
      payload = request.get_json()
      if not payload:
        return BaseResponse.error(
          code=HTTPStatus.BAD_REQUEST,
          message="Missing JSON payload",
          error_details=None
        )
        
      validated_payload = PaymentChannelCreateSchemaGeneral(**payload)
      
      new_data, error = PaymentChannelService.create_payment_channel_data(validated_payload.model_dump())
      
      if error:
        return error
      
      return BaseResponse.success(data=new_data, message="channel created successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )
      
@channel_bp.route('/setting-payment-channel/<uuid:channel_id>/general', methods=['PATCH'])
# @secure()
@jwt_required()
def update_payment_channel_general(channel_id):
    try:
      payload = request.get_json()
      
      if not channel_id and not payload:
        return BaseResponse.error(
          code=HTTPStatus.BAD_REQUEST,
          message="Missing channel_id or JSON payload",
          error_details=None
        )
      
      validated_payload = PaymentChannelUpdateSchemaGeneral(**payload)
      
      update_data, error = PaymentChannelService.update_payment_channel_data(str(channel_id), validated_payload.model_dump())
      
      if error:
        return error
      
      return BaseResponse.success(data=update_data, message="channel Update successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )
      
@channel_bp.route('/setting-payment-channel/<uuid:channel_id>/gateway', methods=['PATCH'])
# @secure()
@jwt_required()
def update_payment_channel_gatway(channel_id):
    try:
      payload = request.get_json()
      
      if not channel_id and not payload:
        return BaseResponse.error(
          code=HTTPStatus.BAD_REQUEST,
          message="Missing channel_id or JSON payload",
          error_details=None
        )
      
      validated_payload = PaymentChannelUpdateSchemaGateway(**payload)
      
      update_data, error = PaymentChannelService.update_payment_channel_data(str(channel_id), validated_payload.model_dump())
      
      if error:
        return error
      
      return BaseResponse.success(data=update_data, message="channel Update successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )
      
@channel_bp.route('/setting-payment-channel/<uuid:channel_id>/update-status', methods=['PATCH'])
# @secure()
@jwt_required()
def update_payment_channel_status(channel_id):
    try:
      payload = request.get_json()
      
      if not channel_id and not payload:
        return BaseResponse.error(
          code=HTTPStatus.BAD_REQUEST,
          message="Missing channel_id or JSON payload",
          error_details=None
        )
      
      validated_payload = PaymentChannelUpdateSchemaStatus(**payload)
      
      update_data, error = PaymentChannelService.update_payment_channel_data(str(channel_id), validated_payload.model_dump())
      
      if error:
        return error
      
      return BaseResponse.success(data=update_data, message="channel Update successfully", code=HTTPStatus.CREATED)
    
    except NotFoundError as e:
      json_logger.error(f"Error fetching Payment Channel for business_id: {g.busines_id}, ting_id: {g.ting_id}", exc_info=True)
      return None, BaseResponse.error(
          code = HTTPStatus.INTERNAL_SERVER_ERROR,
          message = "Error fetching Payment Channel",
          error_details = None
      )