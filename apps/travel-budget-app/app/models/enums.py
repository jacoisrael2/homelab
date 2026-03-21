from enum import Enum


class CurrencyCode(str, Enum):
    EUR = "EUR"
    USD = "USD"
    BRL = "BRL"


class ExpenseCategory(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    TICKETS = "tickets"
    EXTRAS = "extras"
    ACCOMMODATION = "accommodation"


class ReflectionMood(str, Enum):
    GRATEFUL = "grateful"
    TIRED = "tired"
    INSPIRED = "inspired"
    PEACEFUL = "peaceful"
    MIXED = "mixed"
