from flask import g
from microservice_comms import BaseServiceClient, ServiceClientError
from app.core.config import Config
from .logger_helpers import json_logger

class MasterServiceClient(BaseServiceClient):
    BASE_URL = Config.BASE_URL_MASTER
    SERVICE_ID = Config.MICROSERVICE_NAME
    SECRET = Config.SIGNATURE_SECRET
    
    @classmethod
    def create_item_data(cls, payload: dict) -> dict:
        endpoint = f"/internal/selling/master-items"
        response = cls._execute_request("POST", endpoint=endpoint, headers={'X-Business-ID': g.business_id, 'Content-Type': 'application/json'}, json=payload)
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")
        
    @classmethod
    def get_item_data_by_id(cls, item_id: str):
        endpoint = f"/internal/selling/master-items/{item_id}"
        response = cls._execute_request("GET", endpoint=endpoint, headers={'X-Business-ID': g.business_id})
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")
        
    @classmethod
    def get_item_data_batch(cls, item_ids: list[str]):
        endpoint = f"/internal/selling/master-items/batch"
        payload = {"item_ids": item_ids}
        
        response = cls._execute_request("POST", endpoint=endpoint, headers={'X-Business-ID': g.business_id, 'Content-Type': 'application/json'}, json=payload)
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")
        
    @classmethod
    def update_data_item(cls, item_id, payload):
        endpoint = f"/internal/selling/master-items/{item_id}"
        response = cls._execute_request("PATCH", endpoint=endpoint, headers={'X-Business-ID': g.business_id, 'Content-Type': 'application/json'}, json=payload)
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")
        
    @classmethod
    def delete_item_data(cls, item_id: str):
        endpoint = f"/internal/selling/master-items/{item_id}"
        
        response = cls._execute_request("DELETE", endpoint=endpoint, headers={'X-Business-ID': g.business_id})
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")
        
    @classmethod
    def get_data_warehous_by_id(cls, warehous_id):
        endpoint = f"/internal/warehouse/master-data{warehous_id}"
        response = cls._execute_request("GET", endpoint=endpoint, headers={'X-Business-ID': g.business_id})
        try:
            return response.json()
        except ValueError:
            json_logger.error(
                "Invalid JSON response from Business Service",
                extra={"response_text": response.text},
                exc_info=True,
            )
            raise ServiceClientError("Invalid response from Business Service")