"""Uniform JSON error responses for the whole API."""
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        if isinstance(exc, IntegrityError):
            return Response(
                {"success": False, "error": {"detail": "Database integrity error."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return None  # Let Django return a 500 for truly unexpected errors.

    response.data = {"success": False, "error": response.data}
    return response
