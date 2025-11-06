from sqlalchemy import or_
from flask import g
from typing import Tuple, Optional, Dict
from flask_sqlalchemy import SQLAlchemy
from app.models.models import PaymentChannel
from app.helpers.logger_helpers import json_logger
from http import HTTPStatus
from app.helpers.response_helpers import BaseResponse
from app.middleware.error_handler import NotFoundError
from app.db_drivers import postgres_driver_sync
from app.repositories.payment_channel_repo import PaymentChannelRepository
import uuid, json

class PaymentChannelService:
    @staticmethod
    def get_payment_channel_data(filters: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            page = filters.get('page', 1)
            per_page = filters.get('per_page', 10)
            search = filters.get('search', None)
            is_active = filters.get('is_active', None)
            sort_by = filters.get('sort_by', 'created_at')
            sort_order = filters.get('sort_order', 'desc')
            
            channels, total = PaymentChannelRepository.get_channels(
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
                "channel": channels,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "has_next": total > page * per_page
                }
            }
            
            json_logger.info(f"Payment Channel fetched successfully for business_id: {g.business_id}, ting_id: {g.ting_id}, retrieved: {len(channels)} Payment Channel")
            return response_data, None
        
        except NotFoundError as e:
            json_logger.error(f"Error fetching Payment Channel for business_id: {g.business_id}, ting_id: {g.ting_id}", exc_info=True)
            return None, BaseResponse.error(
                code = HTTPStatus.INTERNAL_SERVER_ERROR,
                message = "Error fetching Payment Channel",
                error_details = None
            )

    @staticmethod
    def create_payment_channel_data(payload: dict) -> Tuple[Optional[Dict], Optional[Dict]]:
        try:
            channel_name = payload.get('channel_name')
            if not channel_name:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message="channel name are required",
                    error_details=None
                )
                
            
            paymentGateway = False
            keyStatus = payload.get('key')
            if keyStatus:
                paymentGateway = True            
            with postgres_driver_sync.transaction() as conn:
                existing = PaymentChannelRepository.get_by_name(
                    channel_name = str(channel_name),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn
                )
                if existing:
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"channel_name '{channel_name}' already exists"
                    )
                
                # Buat dict flat, semua value primitif
                channel_data = {
                    "channel_id": str(uuid.uuid4()),
                    "business_id": g.business_id,
                    "ting_id": g.ting_id,
                    "channel_name": str(payload.get('channel_name', '')),
                    "is_cash": bool(payload.get('is_cash', False)),
                    "is_payment_gateway": bool(paymentGateway),
                    "key": json.dumps(payload.get('key')) if json.dumps(payload.get('key')) else None,
                    "payment_method": json.dumps(payload.get('payment_method')) if json.dumps(payload.get('payment_method')) else None,
                    "notes": str(payload.get('notes')) if payload.get('notes') else None,
                    "image": str(payload.get('image')) if payload.get('image') else None,
                    "is_active": bool(payload.get('is_active', True)),
                }

                # Kirim dict flat ke repository
                new_channel = PaymentChannelRepository.create_channel(channel_data, conn=conn)
                error = None

            json_logger.info(
                f"Payment Channel created successfully for business_id: {g.business_id}, ting_id: {g.ting_id}"
            )

            return new_channel, error

        except NotFoundError as e:
            json_logger.error(
                f"Error create Payment Channel for business_id: {g.business_id}, ting_id: {g.ting_id}",
                exc_info=True
            )
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error create Payment Channel",
                error_details=None
            )

    @staticmethod
    def update_payment_channel_data(channel_id: str, payload: dict):
        try:
            with postgres_driver_sync.transaction() as conn:
                channel_by_id = PaymentChannelRepository.get_by_id(channel_id, conn=conn)
            
            print("data : ", channel_by_id)
            
            if not channel_by_id:
                return BaseResponse.error(message="Channel not found")

            channel = channel_by_id[0]  # Ambil dict pertama
            
            if not channel_id:
                return None, BaseResponse.error(
                    code=HTTPStatus.BAD_REQUEST,
                    message="channel_id is required"
                )
            
            paymentGateway = False
            keyStatus = payload.get('key')
            if keyStatus:
                paymentGateway = True   
            
            print("channel name : ", channel['channel_name'])
            print("channel key : ", channel['key'])
            
            
            with postgres_driver_sync.transaction() as conn:
                existing = PaymentChannelRepository.get_by_name(
                    channel_name=str(payload.get('channel_name')),
                    business_id=g.business_id,
                    ting_id=g.ting_id,
                    conn=conn
                )

                print("CHANNEL", existing)

                if existing[0]["channel_id"] != uuid.UUID(channel_id):
                    return None, BaseResponse.error(
                        code=HTTPStatus.CONFLICT,
                        message=f"channel_name '{payload.get('channel_name')}' already exists"
                    )
                
                channel_data = {
                    "channel_name": str(payload.get("channel_name", channel["channel_name"])),
                    "is_cash": bool(payload["is_cash"]) if "is_cash" in payload else channel["is_cash"],
                    "is_payment_gateway": bool(paymentGateway) if paymentGateway is not None else channel["is_payment_gateway"],
                    "key": json.dumps(payload.get("key")) if payload.get("key") is not None else channel["key"],
                    "payment_method": json.dumps(payload.get("payment_method")) if payload.get("payment_method") is not None else channel["payment_method"],
                    "notes": str(payload["notes"]) if "notes" in payload else channel["notes"],
                    "image": str(payload["image"]) if "image" in payload else channel["image"],
                    "is_active": bool(payload["is_active"]) if "is_active" in payload else channel["is_active"],
                }
                
                updated_channel = PaymentChannelRepository.update_channel_partial(channel_id, channel_data, conn=conn)
                
            json_logger.info(f"Payment Channel updated successfully for channel_id: {channel_id}, business_id: {g.business_id}, ting_id: {g.ting_id}")

            return updated_channel, None
        except NotFoundError:
            json_logger.error(f"Error updating Payment Channel for channel_id: {channel_id}, business_id: {g.business_id}, ting_id: {g.ting_id}", exc_info=True)
            return None, BaseResponse.error(
                code=HTTPStatus.INTERNAL_SERVER_ERROR,
                message="Error updating Payment Channel"
            )
        