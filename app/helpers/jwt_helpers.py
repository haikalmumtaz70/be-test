import jwt
from datetime import datetime, timedelta
from flask import current_app, request, g
from functools import wraps
from .response_helpers import BaseResponse

# Create a simple class to manage JWT responses
class JWTManager:
    def __init__(self):
        self._expired_callback = None
        self._invalid_callback = None
        self._unauthorized_callback = None

    def expired_token_loader(self, callback):
        self._expired_callback = callback
        return callback

    def invalid_token_loader(self, callback):
        self._invalid_callback = callback
        return callback

    def unauthorized_loader(self, callback):
        self._unauthorized_callback = callback
        return callback

    def init_app(self, app):
        pass

    def handle_expired_token(self):
        if self._expired_callback:
            return self._expired_callback(None, None)
        return BaseResponse.error(message="Token has expired", code=401)

    def handle_invalid_token(self, error_string):
        if self._invalid_callback:
            return self._invalid_callback(error_string)
        return BaseResponse.error(message="Invalid token", code=401)

    def handle_unauthorized(self):
        if self._unauthorized_callback:
            return self._unauthorized_callback("Missing token")
        return BaseResponse.error(message="Missing authorization header", code=401)

# Change from:
# jwt = JWTManager()
# To:
jwt_manager = JWTManager()  # For handling JWT responses
jwt_module = jwt  # For actual JWT operations

def jwt_required():
    """
    Decorator untuk memvalidasi JWT token pada request.
    Emulates flask_jwt_extended's @jwt_required decorator
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                return BaseResponse.error(message="Missing authorization header", code=401)
            
            try:
                token_parts = auth_header.split()
                if len(token_parts) != 2 or token_parts[0].lower() != 'bearer':
                    return BaseResponse.error(message="Invalid authorization header format", code=401)
                
                ting_id = request.headers.get('X-Ting-ID')
                print(ting_id)
                if not ting_id:
                    return BaseResponse.error(message="Ting ID missing", code=401)

                g.ting_id = ting_id
                
                token = token_parts[1]
                payload = JWTTokenManager.verify_token(token)
                
                metadata = payload.get("metadata", {})
                if not metadata:
                    # json_logger.warning("Metadata tidak ditemukan dalam JWT")
                    return BaseResponse.error(
                        "User profile is incomplete. Please contact administrator.", 401
                    )

                # Ambil business_id pertama dari metadata
                business_id = next(iter(metadata.keys()), None)
                g.business_id = business_id
                
                # Store payload in request context to emulate flask_jwt_extended behavior
                request.jwt_payload = payload
                return f(*args, **kwargs)
            
            except jwt.ExpiredSignatureError:
                return BaseResponse.error(message="Token has expired", code=401)
            except jwt.InvalidTokenError:
                return BaseResponse.error(message="Invalid token", code=401)
            
        return decorated_function
    return decorator

def get_jwt_identity():
    """
    Emulates flask_jwt_extended's get_jwt_identity()
    """
    return request.jwt_payload

def get_jwt():
    """
    Emulates flask_jwt_extended's get_jwt()
    """
    return request.jwt_payload

class JWTTokenManager:
    @staticmethod
    def create_access_token(identity: str, token_id: str, additional_claims: dict = None):
        """
        Membuat JWT access token dengan klaim tambahan.
        """
        default_claims = {
            "sub": identity,
            "type": "access",
            "fullname": "Unknown User",
            "metadata": [],
            "token_id": token_id,
            "exp": datetime.utcnow() + timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES']),
            "iat": datetime.utcnow()
        }
        if additional_claims:
            default_claims.update(additional_claims)  
        
        return jwt_module.encode(  # Changed from jwt.encode to jwt_module.encode
            default_claims, 
            current_app.config['JWT_SECRET_KEY'], 
            algorithm='HS256'
        )

    @staticmethod
    def create_refresh_token(identity: str, token_id: str, additional_claims: dict = None):
        """
        Membuat JWT refresh token dengan klaim tambahan.
        """
        default_claims = {
            "sub": identity,
            "type": "refresh",
            "fullname": "Unknown User",
            "metadata": [],
            "token_id": token_id,
            "exp": datetime.utcnow() + timedelta(seconds=current_app.config['JWT_REFRESH_TOKEN_EXPIRES']),
            "iat": datetime.utcnow()
        }
        if additional_claims:
            default_claims.update(additional_claims)  
        
        return jwt_module.encode(  # Changed from jwt.encode to jwt_module.encode
            default_claims, 
            current_app.config['JWT_SECRET_KEY'], 
            algorithm='HS256'
        )

    @staticmethod
    def verify_token(token: str):
        """
        Verifikasi dan decode token JWT.
        """
        try:
            return jwt_module.decode(  # Changed from jwt.decode to jwt_module.decode
                token, 
                current_app.config['JWT_SECRET_KEY'], 
                algorithms=['HS256']
            )
        except jwt.ExpiredSignatureError:
            raise jwt.ExpiredSignatureError("Token has expired")
        except jwt.InvalidTokenError as e:
            if "Signature verification failed" in str(e):
                raise jwt.InvalidTokenError("Invalid token signature")
            raise jwt.InvalidTokenError("Invalid token")

# Update the decorators to use jwt_manager instead of jwt
@jwt_manager.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return BaseResponse.error(message="Token has expired", code=401)

@jwt_manager.invalid_token_loader
def invalid_token_callback(error_string):
    if "Signature verification failed" in error_string:
        return BaseResponse.error(message="Invalid token signature", code=401)
    return BaseResponse.error(message="Invalid token", code=401)

@jwt_manager.unauthorized_loader
def unauthorized_callback(error_string):
    return BaseResponse.error(message="Missing or invalid authorization header", code=401)