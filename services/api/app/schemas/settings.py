from pydantic import BaseModel


class ModelConfigUpdate(BaseModel):
    cheap: str = "gpt-4o-mini"
    powerful: str = "claude-sonnet-4-20250514"
    code: str = "claude-sonnet-4-20250514"
    vision: str = "gpt-4o"
    image: str = "dall-e-3"
    video: str = "runway-gen3"
    audio: str = "elevenlabs-multilingual-v2"
