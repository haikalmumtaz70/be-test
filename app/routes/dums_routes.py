from http import HTTPStatus
import uuid
from flask import Blueprint, jsonify, request, g
from app.helpers.response_helpers import BaseResponse
from app.helpers.logger_helpers import json_logger
from app.helpers.jwt_helpers import JWTTokenManager
from app.middleware.error_handler import NotFoundError

dumm_bp = Blueprint('dumm_bp', __name__)

@dumm_bp.route('v1/dummy', methods=['GET'])
def get_dummy_token():
    try:
        user_id = "eb4fdb5e-ff6b-4f5b-b05b-cde74d6bf68c"
        token_id = str(uuid.uuid4())
        
        business_id = "443a3a11-0475-4463-8adc-9221716e9bce"
        
        additional_claims = {
            "fullname": "Tes User",
            "email": "tesUser@mail.c",
            "metadata": {
                business_id: {}
            },
            "access": "admin",
            "token_id": token_id,
        }
        
        token = JWTTokenManager.create_access_token(
            identity=user_id,
            token_id=token_id,
            additional_claims=additional_claims
        )

        return BaseResponse.success(
            data=token,
            message="Dummy token generated successfully",
            code=HTTPStatus.OK
        )
    except NotFoundError as e:
        json_logger.error(f"Error in get_dummy_token route: {str(e)}", exc_info=True)
        return BaseResponse.error(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            message="Internal server error",
            error_details=None
        )
