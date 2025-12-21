import pytest
from fastapi import HTTPException

from app.services.messages import MessageService


def test_validate_content_empty():
    svc = MessageService(None, None, None)
    with pytest.raises(HTTPException):
        svc.validate_content("")


def test_validate_content_too_long():
    svc = MessageService(None, None, None)
    with pytest.raises(HTTPException):
        svc.validate_content("x" * 5000)


def test_validate_content_ok():
    svc = MessageService(None, None, None)
    assert svc.validate_content(" hi ") == "hi"
