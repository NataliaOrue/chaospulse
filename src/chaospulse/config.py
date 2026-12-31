from pathlib import Path

import yaml
from pydantic import BaseModel, Field

class FaultConfig(BaseModel):
    latency_ms: int = 0
    error_rate: float = 0.0
    error_status: int = 500

class ChaosConfig(BaseModel):
    target_url: str
    port: int = 8001
    fault: FaultConfig = Field(default_factory=FaultConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ChaosConfig":
        data = yaml.safe_load(Path(path).read_text())
        return cls.model_validate(data)