from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CurrencyRead(BaseModel):
    code: str
    name: str
    symbol: str
    type: str
    is_active: bool
    peg_to: Optional[str] = None

    model_config = {"from_attributes": True}


class ExchangeRateRead(BaseModel):
    id: int
    base_currency: str
    target_currency: str
    rate: float
    source: Optional[str] = None
    fetched_at: datetime

    model_config = {"from_attributes": True}


class TripCurrencySettingsRead(BaseModel):
    trip_id: str
    base_currency_code: str
    auto_convert: bool
    custom_usdc_rate: Optional[float] = None
    custom_usdt_rate: Optional[float] = None

    model_config = {"from_attributes": True}


class TripCurrencySettingsCreate(BaseModel):
    base_currency_code: str
    auto_convert: bool = True
    custom_usdc_rate: Optional[float] = None
    custom_usdt_rate: Optional[float] = None


class TripCurrencySettingsUpdate(BaseModel):
    auto_convert: Optional[bool] = None
    custom_usdc_rate: Optional[float] = None
    custom_usdt_rate: Optional[float] = None


class ConvertRequest(BaseModel):
    amount: float
    from_currency: str
    to_currency: str
    trip_id: Optional[str] = None


class ConvertResponse(BaseModel):
    amount: float
    from_currency: str
    to_currency: str
    converted_amount: float
    rate_used: float
    is_stablecoin_peg: bool = False
