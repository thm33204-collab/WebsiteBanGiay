"""Custom exception handling for DRF."""
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger('apps')


def custom_exception_handler(exc, context):
    """
    Returns a consistent error response format:
    {
        "error": { "code": "...", "message": "...", "details": {...} }
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            'error': {
                'code': _get_error_code(exc),
                'message': _get_error_message(exc, response),
                'details': response.data if isinstance(exc, ValidationError) else None,
            }
        }
        response.data = error_data
    else:
        logger.exception('Unhandled exception', exc_info=exc)
        return Response(
            {'error': {'code': 'server_error', 'message': 'Có lỗi xảy ra. Vui lòng thử lại sau.', 'details': None}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response


def _get_error_code(exc):
    code_map = {
        'AuthenticationFailed': 'authentication_failed',
        'NotAuthenticated': 'not_authenticated',
        'PermissionDenied': 'permission_denied',
        'NotFound': 'not_found',
        'MethodNotAllowed': 'method_not_allowed',
        'Throttled': 'throttled',
        'ValidationError': 'validation_error',
    }
    return code_map.get(type(exc).__name__, 'error')


def _get_error_message(exc, response):
    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, list):
            return str(exc.detail[0]) if exc.detail else 'Lỗi không xác định'
        if isinstance(exc.detail, dict):
            for key, value in exc.detail.items():
                if isinstance(value, list) and value:
                    return f'{key}: {value[0]}'
            return 'Dữ liệu không hợp lệ'
        return str(exc.detail)
    return 'Có lỗi xảy ra'
