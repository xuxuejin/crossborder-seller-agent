from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PreviewImageIn(BaseModel):
    name: str | None = None
    url: str = Field(min_length=1)


class ProductIngestIn(BaseModel):
    parent_sku: str | None = Field(default=None, max_length=128)
    sku: str = Field(min_length=1, max_length=128)
    source_platform: str = Field(min_length=1, max_length=32)
    source_url: str | None = None

    category_path: str | None = Field(default=None, max_length=500)
    title: str = Field(min_length=1, max_length=500)
    price: Decimal | None = None
    shipping_fee: Decimal | None = None
    currency: str = Field(default="USD", max_length=8)
    stock: int | None = None

    product_length: str | None = Field(default=None, max_length=32)
    product_width: str | None = Field(default=None, max_length=32)
    product_height: str | None = Field(default=None, max_length=32)
    product_weight: str | None = Field(default=None, max_length=32)

    package_length: str | None = Field(default=None, max_length=32)
    package_width: str | None = Field(default=None, max_length=32)
    package_height: str | None = Field(default=None, max_length=32)
    package_weight: str | None = Field(default=None, max_length=32)

    basic_info: dict[str, Any] = Field(default_factory=dict)
    product_features: list[str] = Field(default_factory=list)

    preview_images: list[PreviewImageIn] = Field(default_factory=list)

    raw_payload: dict[str, Any] | None = None


class SourceItemRead(BaseModel):
    sku: str
    source_platform: str
    title: str
    price: Decimal | None
    currency: str

    model_config = ConfigDict(from_attributes=True)
