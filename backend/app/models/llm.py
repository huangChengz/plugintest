from sqlalchemy import Column, String, Text, Boolean, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin
import enum


class LLMProvider(str, enum.Enum):
    """LLM provider enumeration."""
    OPENAI = "openai"
    CLAUDE = "claude"
    ZHIPU = "zhipu"
    CUSTOM = "custom"


class LLMConfig(Base, UUIDMixin, TimestampMixin):
    """LLM configuration model."""
    __tablename__ = "llm_configs"

    # Configuration name
    name = Column(String(100), nullable=False)

    # Provider
    provider = Column(SQLEnum(LLMProvider), nullable=False, default=LLMProvider.OPENAI)

    # Model configuration
    model_name = Column(String(100), nullable=False)

    # API credentials (encrypted in production)
    api_key = Column(Text, nullable=True)
    api_base = Column(String(255), nullable=True)  # Custom API endpoint

    # Generation parameters
    temperature = Column(Integer, nullable=False, default=75)  # 0-100 scale
    max_tokens = Column(Integer, nullable=False, default=4000)
    top_p = Column(Integer, nullable=False, default=95)  # 0-100 scale

    # System prompt
    system_prompt = Column(Text, nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)

    # Usage settings
    use_case = Column(String(50), nullable=True)  # generation, polish, translation

    # Creator
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationships
    creator_user = relationship("User")
