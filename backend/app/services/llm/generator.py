"""
Content Generation Service - Generate and polish content using LLM.
"""
from typing import Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session
from app.models.llm import LLMConfig
from app.models.content import Content
from app.services.llm.adapter import generate_with_config, get_llm_adapter
import json


# Default prompts for content generation
DEFAULT_GENERATION_PROMPT = """请根据以下要求生成内容：

{prompt}

请生成专业、流畅的内容。"""


DEFAULT_POLISH_PROMPT = """请润色以下内容，使其更加专业、通顺和清晰：

{content}

请保持原意，只进行润色和优化，不要添加额外内容。"""


class ContentGenerationService:
    """Service for generating and polishing content."""

    def __init__(self, db: Session):
        self.db = db

    def get_config(self, config_id: Optional[UUID] = None, use_case: Optional[str] = None) -> Optional[LLMConfig]:
        """Get LLM configuration by ID or use case."""
        if config_id:
            return self.db.query(LLMConfig).filter(LLMConfig.id == config_id).first()

        if use_case:
            # Try default config first
            config = self.db.query(LLMConfig).filter(
                LLMConfig.use_case == use_case,
                LLMConfig.is_default == True,
                LLMConfig.is_active == True
            ).first()

            if not config:
                # Fallback to any active config for this use case
                config = self.db.query(LLMConfig).filter(
                    LLMConfig.use_case == use_case,
                    LLMConfig.is_active == True
                ).first()

            return config

        # Default: get any active config
        return self.db.query(LLMConfig).filter(
            LLMConfig.is_active == True
        ).first()

    async def generate_content(
        self,
        target_type: str,
        target_id: UUID,
        prompt: str,
        config_id: Optional[UUID] = None,
        use_case: str = "generation",
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate content using LLM.

        Args:
            target_type: Type of target (scene, equipment, data, etc.)
            target_id: ID of the target entity
            prompt: Generation prompt
            config_id: Specific LLM config to use
            use_case: Use case for selecting default config
            max_tokens: Override max tokens
            temperature: Override temperature

        Returns:
            Dict with generated_text, config_id, model_name, provider
        """
        config = self.get_config(config_id=config_id, use_case=use_case)
        if not config:
            raise ValueError("没有可用的 LLM 配置，请先配置 LLM")

        if not config.api_key:
            raise ValueError("LLM 配置缺少 API Key")

        # Build the prompt
        full_prompt = DEFAULT_GENERATION_PROMPT.format(prompt=prompt)

        # Generate content
        generated_text = await generate_with_config(
            config=config,
            prompt=full_prompt,
            system_prompt=config.system_prompt,
            max_tokens=max_tokens,
            temperature=temperature
        )

        return {
            "generated_text": generated_text,
            "config_id": config.id,
            "model_name": config.model_name,
            "provider": config.provider.value
        }

    async def polish_content(
        self,
        content_id: UUID,
        instructions: Optional[str] = None,
        config_id: Optional[UUID] = None,
        use_case: str = "polish"
    ) -> Dict[str, Any]:
        """
        Polish existing content using LLM.

        Args:
            content_id: ID of content to polish
            instructions: Additional instructions for polishing
            config_id: Specific LLM config to use
            use_case: Use case for selecting default config

        Returns:
            Dict with polished_text, config_id, model_name, provider
        """
        # Get the original content
        content = self.db.query(Content).filter(Content.id == content_id).first()
        if not content:
            raise ValueError("内容不存在")

        original_text = content.content_data
        if not original_text:
            raise ValueError("内容为空，无法润色")

        config = self.get_config(config_id=config_id, use_case=use_case)
        if not config:
            raise ValueError("没有可用的 LLM 配置，请先配置 LLM")

        if not config.api_key:
            raise ValueError("LLM 配置缺少 API Key")

        # Build the polish prompt
        instructions_text = instructions or DEFAULT_POLISH_PROMPT
        if instructions and "{content}" in instructions:
            full_prompt = instructions.format(content=original_text)
        else:
            full_prompt = instructions_text.format(content=original_text)

        # Generate polished content
        polished_text = await generate_with_config(
            config=config,
            prompt=full_prompt,
            system_prompt=config.system_prompt
        )

        return {
            "polished_text": polished_text,
            "original_content_id": content_id,
            "config_id": config.id,
            "model_name": config.model_name,
            "provider": config.provider.value
        }

    async def generate_and_save_content(
        self,
        target_type: str,
        target_id: UUID,
        prompt: str,
        created_by: UUID,
        config_id: Optional[UUID] = None,
        use_case: str = "generation",
        version_note: Optional[str] = None,
        is_current: bool = False
    ) -> Content:
        """
        Generate content and save as a new content version.

        Returns:
            The created Content object
        """
        # Generate content
        result = await self.generate_content(
            target_type=target_type,
            target_id=target_id,
            prompt=prompt,
            config_id=config_id,
            use_case=use_case
        )

        # Get the latest version number for this target
        latest = self.db.query(Content).filter(
            Content.target_type == target_type,
            Content.target_id == target_id
        ).order_by(Content.version.desc()).first()

        new_version = (latest.version + 1) if latest else 1

        # If setting as current, unset other current versions
        if is_current:
            self.db.query(Content).filter(
                Content.target_type == target_type,
                Content.target_id == target_id,
                Content.is_current == True
            ).update({"is_current": False})

        # Create new content version
        db_content = Content(
            target_type=target_type,
            target_id=target_id,
            version=new_version,
            version_note=version_note or f"LLM 生成内容 (使用 {result['model_name']})",
            content_data=result["generated_text"],
            is_current=is_current,
            is_confirmed=False,
            created_by=created_by
        )

        self.db.add(db_content)
        self.db.commit()
        self.db.refresh(db_content)

        return db_content

    async def polish_and_save_content(
        self,
        content_id: UUID,
        created_by: UUID,
        instructions: Optional[str] = None,
        config_id: Optional[UUID] = None,
        use_case: str = "polish",
        version_note: Optional[str] = None
    ) -> Content:
        """
        Polish content and save as a new version.

        Returns:
            The created Content object
        """
        # Get original content
        original_content = self.db.query(Content).filter(Content.id == content_id).first()
        if not original_content:
            raise ValueError("内容不存在")

        # Polish content
        result = await self.polish_content(
            content_id=content_id,
            instructions=instructions,
            config_id=config_id,
            use_case=use_case
        )

        # Get version number
        latest = self.db.query(Content).filter(
            Content.target_type == original_content.target_type,
            Content.target_id == original_content.target_id
        ).order_by(Content.version.desc()).first()

        new_version = (latest.version + 1) if latest else 1

        # Create new content version
        db_content = Content(
            target_type=original_content.target_type,
            target_id=original_content.target_id,
            version=new_version,
            version_note=version_note or f"LLM 润色内容 (使用 {result['model_name']})",
            content_data=result["polished_text"],
            is_current=False,
            is_confirmed=False,
            created_by=created_by
        )

        self.db.add(db_content)
        self.db.commit()
        self.db.refresh(db_content)

        return db_content
