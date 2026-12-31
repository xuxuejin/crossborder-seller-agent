import logging

from fastapi import APIRouter

router = APIRouter(prefix="/user", tags=["user"])
logger = logging.getLogger(__name__)
