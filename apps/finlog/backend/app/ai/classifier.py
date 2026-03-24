"""
AI Service - Transaction classification and financial insights
"""
import json
import logging
from typing import Optional

from app.core.config import settings

logger = logging.getLogger("finlog")


class AIService:
    """OpenAI-powered transaction classification and insights."""

    def __init__(self):
        self.enabled = settings.AI_ENABLED and bool(settings.OPENAI_API_KEY)
        self._client = None

    @property
    def client(self):
        if not self._client and self.enabled:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    async def classify_transaction(
        self,
        description: str,
        amount: float,
        txn_type: str,
        available_categories: list[str],
    ) -> dict:
        """Classify a transaction into a category."""

        if not self.enabled:
            return {"category": None, "confidence": 0.0}

        categories_str = ", ".join(available_categories)
        prompt = f"""Classify this Brazilian bank transaction into one of the following categories.

Transaction:
- Description: {description}
- Amount: R$ {amount:.2f}
- Type: {txn_type}

Available categories: {categories_str}

Respond ONLY with a JSON object like:
{{"category": "category name here", "confidence": 0.95}}

Rules:
- Pick the MOST appropriate category from the list
- If unsure, use "Outros"
- confidence is a float between 0 and 1
- Never add explanation, ONLY the JSON"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=100,
            )
            raw = response.choices[0].message.content.strip()
            # Strip markdown code blocks if present
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as e:
            logger.error(f"AI classification error: {e}")
            return {"category": None, "confidence": 0.0}

    async def classify_batch(
        self,
        transactions: list[dict],
        available_categories: list[str],
    ) -> list[dict]:
        """Classify multiple transactions in parallel."""
        import asyncio
        tasks = [
            self.classify_transaction(
                description=txn["description"],
                amount=float(txn["amount"]),
                txn_type=txn["type"],
                available_categories=available_categories,
            )
            for txn in transactions
        ]
        return list(await asyncio.gather(*tasks))

    async def generate_insights(self, financial_data: dict) -> dict:
        """Generate personalized financial insights."""

        if not self.enabled:
            return {
                "insights": ["Ative a IA para obter insights personalizados."],
                "spending_alerts": [],
                "suggestions": [],
            }

        prompt = f"""Analise esses dados financeiros de um usuário brasileiro e forneça insights úteis em português.

Dados do mês atual:
- Receita total: R$ {financial_data.get('income', 0):.2f}
- Despesas totais: R$ {financial_data.get('expenses', 0):.2f}
- Saldo: R$ {financial_data.get('balance', 0):.2f}
- Taxa de poupança: {financial_data.get('savings_rate', 0):.1f}%
- Top categorias de gasto: {json.dumps(financial_data.get('top_categories', []), ensure_ascii=False)}

Responda APENAS com JSON no formato:
{{
  "insights": ["insight1", "insight2", "insight3"],
  "spending_alerts": ["alerta1", "alerta2"],
  "suggestions": ["sugestão1", "sugestão2"]
}}

Seja específico, prático e use os dados reais. Máximo 3 itens por lista."""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500,
            )
            raw = response.choices[0].message.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as e:
            logger.error(f"AI insights error: {e}")
            return {
                "insights": ["Não foi possível gerar insights no momento."],
                "spending_alerts": [],
                "suggestions": [],
            }


ai_service = AIService()
