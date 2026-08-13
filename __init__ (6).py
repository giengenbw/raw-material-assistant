"""Domain models and user-facing errors."""
from datetime import date, datetime
from pydantic import BaseModel, Field, model_validator

class AssistantError(Exception): pass
class ConfigurationError(AssistantError): pass
class AuthenticationError(AssistantError): pass
class DataSourcePermissionError(AssistantError): pass
class DataSourceError(AssistantError): pass
class DataValidationError(AssistantError): pass
class InsufficientDataError(AssistantError): pass
class CalculationError(AssistantError): pass
class ReportGenerationError(AssistantError): pass

class SourceMetadata(BaseModel):
    source: str
    description: str
    endpoint: str | None = None
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    is_demo: bool = False

class CostInput(BaseModel):
    supplier_name: str
    part_number: str
    annual_quantity: float = Field(gt=0)
    current_unit_price: float = Field(gt=0)
    currency: str
    material_type: str
    part_weight_kg: float | None = Field(default=None, ge=0)
    scrap_rate: float = Field(default=0, ge=0)
    raw_material_share: float | None = Field(default=None, ge=0, le=1)
    pass_through_factor: float = Field(default=1, ge=0, le=1)
    baseline_material_price_per_kg: float | None = Field(default=None, gt=0)

class EmailInput(BaseModel):
    recipient_name: str
    supplier_name: str
    part_numbers: list[str]
    material_name: str
    observation_start: date
    observation_end: date
    market_change_1m: float | None = None
    market_change_3m: float | None = None
    market_change_6m: float | None = None
    market_change_12m: float | None = None
    estimated_cost_effect: float | None = None
    requested_reduction: float | None = None
    requested_effective_date: date | None = None
    response_deadline: date | None = None
    evidence_summary: str
    confidence_level: str
    sender_role: str = "Purchasing"
    @model_validator(mode="after")
    def validate_period(self):
        if self.observation_end < self.observation_start:
            raise ValueError("observation_end must not precede observation_start")
        return self
