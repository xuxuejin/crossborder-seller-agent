from decimal import Decimal
from typing import Any

from sqlalchemy import JSON, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SourceItem(Base):
    """原始采集表：插件采集的 SKU"""

    __tablename__ = "source_items"

    id: Mapped[int] = mapped_column(primary_key=True, comment="主键ID")

    # 分组与来源
    parent_sku: Mapped[str | None] = mapped_column(
        String(128),
        index=True,
        comment="父SKU（插件采集时指定，用于将同款多个变体归组）",
    )
    sku: Mapped[str] = mapped_column(
        String(128), index=True, comment="商品SKU（对应页面 Item Code）"
    )
    source_platform: Mapped[str] = mapped_column(
        String(32), index=True, comment="来源平台，如 giga/amazon/temu"
    )
    source_url: Mapped[str | None] = mapped_column(Text, comment="来源商品页面链接")

    # 核心展示与价格库存
    category_path: Mapped[str | None] = mapped_column(
        String(500), comment="类目路径，如 家具 / 卧室家具 / 床垫"
    )
    title: Mapped[str] = mapped_column(String(500), comment="商品原始标题")
    price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), comment="商品单价")
    shipping_fee: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), comment="预估运费"
    )
    currency: Mapped[str] = mapped_column(
        String(8), default="USD", comment="币种，如 USD"
    )
    stock: Mapped[int | None] = mapped_column(comment="库存数量")

    # 产品尺寸（保留原单位文本，适配美区 in/lb 与加区 cm/kg）
    product_length: Mapped[str | None] = mapped_column(
        String(32), comment="产品组装长度（带单位文本，如 80.00 in / 203 cm）"
    )
    product_width: Mapped[str | None] = mapped_column(
        String(32), comment="产品组装宽度（带单位文本）"
    )
    product_height: Mapped[str | None] = mapped_column(
        String(32), comment="产品组装高度（带单位文本）"
    )
    product_weight: Mapped[str | None] = mapped_column(
        String(32), comment="产品重量（带单位文本，如 135.00 lb / 61 kg）"
    )

    # 包装尺寸（保留原单位文本）
    package_length: Mapped[str | None] = mapped_column(
        String(32), comment="包装长度（带单位文本）"
    )
    package_width: Mapped[str | None] = mapped_column(
        String(32), comment="包装宽度（带单位文本）"
    )
    package_height: Mapped[str | None] = mapped_column(
        String(32), comment="包装高度（带单位文本）"
    )
    package_weight: Mapped[str | None] = mapped_column(
        String(32), comment="包装重量（带单位文本）"
    )

    # 其余基础信息
    basic_info: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        default=dict,
        comment="其他基础信息JSON（产地、产品类型、颜色、材质、风格、床垫尺寸、适用场景等）",
    )
    product_features: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        comment="产品特点/卖点列表",
    )

    # 图片与素材包（异步处理）
    preview_images: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        comment="页面展示的预览图URL列表（小图，插件直接抓取）",
    )
    asset_package_url: Mapped[str | None] = mapped_column(
        Text,
        comment="大健等平台的原始素材包下载链接",
    )
    oss_images: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        comment="后台异步下载解压并上传OSS后的高清图片URL列表",
    )
    media_status: Mapped[str] = mapped_column(
        String(32),
        default="none",
        index=True,
        comment="图片处理状态：none(无素材包)/pending(待处理)/processing(处理中)/ready(已就绪)/failed(失败)",
    )
    media_error: Mapped[str | None] = mapped_column(
        Text,
        comment="素材包下载或上传OSS失败时的错误信息",
    )

    # 原始快照兜底
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        comment="插件采集的完整原始JSON快照，用于留底排查与后续补字段",
    )


class ListingDraft(Base):
    """待发布表：AI 改写后的商品草稿"""

    __tablename__ = "listing_drafts"

    id: Mapped[int] = mapped_column(primary_key=True, comment="主键ID")
    source_item_id: Mapped[int] = mapped_column(
        ForeignKey("source_items.id", ondelete="CASCADE"),
        index=True,
        comment="关联的原始采集商品ID（source_items.id）",
    )

    # 目标平台
    target_platform: Mapped[str] = mapped_column(
        String(32), index=True, comment="目标发布平台，如 amazon/walmart"
    )
    parent_sku: Mapped[str | None] = mapped_column(
        String(128), index=True, comment="父SKU（继承自source_items，合并变体时使用）"
    )
    sku: Mapped[str] = mapped_column(
        String(128), index=True, comment="发布SKU（对应 Item Code 或自定义SKU）"
    )

    # AI 加工后的文案
    ai_title: Mapped[str] = mapped_column(String(500), comment="AI改写后的标题")
    ai_features: Mapped[list[str]] = mapped_column(
        JSON, default=list, comment="AI改写后的产品卖点/五点描述列表"
    )
    ai_description: Mapped[str | None] = mapped_column(Text, comment="AI生成的商品描述")

    # 待发布定价与库存
    sale_price: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), comment="拟发布售价"
    )
    currency: Mapped[str] = mapped_column(
        String(8), default="USD", comment="售价币种，如 USD/CAD"
    )
    stock: Mapped[int | None] = mapped_column(comment="拟发布库存")

    # 状态与异常
    status: Mapped[str] = mapped_column(
        String(32),
        default="draft",
        index=True,
        comment="草稿状态：draft(草稿)/ready(待发布)/published(已发布)/failed(发布失败)",
    )
    last_error: Mapped[str | None] = mapped_column(Text, comment="最近一次发布失败原因")
