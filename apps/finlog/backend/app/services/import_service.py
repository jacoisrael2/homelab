"""
Import Service - Parse OFX, CSV, Excel files into transactions
"""
import io
import logging
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional
import zipfile

logger = logging.getLogger("financeai")


@dataclass
class ParsedTransaction:
    description: str
    amount: Decimal
    type: str  # income | expense
    date: datetime
    reference_id: Optional[str] = None
    account: Optional[str] = None
    bank: Optional[str] = None


class OFXParser:
    """Parse OFX/QFX bank statements."""

    def parse(self, content: bytes) -> list[ParsedTransaction]:
        try:
            import ofxparse

            ofx = ofxparse.OfxParser.parse(io.BytesIO(content))
            transactions = []

            for account in ofx.accounts:
                bank = getattr(account, "institution", {})
                bank_name = getattr(bank, "organization", None) if bank else None

                for stmt_txn in account.statement.transactions:
                    amount = Decimal(str(abs(stmt_txn.amount)))
                    txn_type = "income" if stmt_txn.amount > 0 else "expense"

                    transactions.append(
                        ParsedTransaction(
                            description=stmt_txn.memo or stmt_txn.payee or "Unknown",
                            amount=amount,
                            type=txn_type,
                            date=stmt_txn.date,
                            reference_id=stmt_txn.id,
                            account=str(account.account_id) if account.account_id else None,
                            bank=bank_name,
                        )
                    )

            return transactions
        except Exception as e:
            logger.error(f"OFX parse error: {e}")
            raise ValueError(f"Failed to parse OFX file: {e}")


class CSVParser:
    """Parse CSV bank statements with column detection."""

    # Common column name variants
    DATE_COLS = ["data", "date", "dt", "data_lancamento", "data lançamento"]
    DESC_COLS = ["descricao", "descrição", "description", "memo", "historico", "histórico"]
    AMOUNT_COLS = ["valor", "value", "amount", "montante"]
    TYPE_COLS = ["tipo", "type", "credito_debito", "crédito/débito"]
    DEBIT_COLS = ["debito", "débito", "debit", "saída", "saida"]
    CREDIT_COLS = ["credito", "crédito", "credit", "entrada"]

    def parse(self, content: bytes) -> list[ParsedTransaction]:
        try:
            import pandas as pd

            # Try different encodings
            for encoding in ["utf-8", "latin1", "cp1252"]:
                try:
                    df = pd.read_csv(io.BytesIO(content), encoding=encoding, sep=None, engine="python")
                    break
                except Exception:
                    continue
            else:
                raise ValueError("Could not decode CSV file")

            # Normalize column names
            df.columns = [str(c).lower().strip() for c in df.columns]

            date_col = self._find_col(df.columns, self.DATE_COLS)
            desc_col = self._find_col(df.columns, self.DESC_COLS)
            amount_col = self._find_col(df.columns, self.AMOUNT_COLS)
            debit_col = self._find_col(df.columns, self.DEBIT_COLS)
            credit_col = self._find_col(df.columns, self.CREDIT_COLS)

            if not date_col or not desc_col:
                raise ValueError("Could not identify required columns (date, description)")

            transactions = []
            for _, row in df.iterrows():
                try:
                    date = pd.to_datetime(row[date_col], dayfirst=True)
                    description = str(row[desc_col]).strip()

                    if amount_col:
                        raw = str(row[amount_col]).replace(".", "").replace(",", ".").replace("R$", "").strip()
                        amount_val = float(raw)
                        amount = Decimal(str(abs(amount_val)))
                        txn_type = "income" if amount_val > 0 else "expense"
                    elif debit_col and credit_col:
                        debit_raw = str(row.get(debit_col, "0") or "0").replace(".", "").replace(",", ".").strip()
                        credit_raw = str(row.get(credit_col, "0") or "0").replace(".", "").replace(",", ".").strip()
                        debit = float(debit_raw) if debit_raw else 0
                        credit = float(credit_raw) if credit_raw else 0
                        if credit > 0:
                            amount = Decimal(str(credit))
                            txn_type = "income"
                        else:
                            amount = Decimal(str(abs(debit)))
                            txn_type = "expense"
                    else:
                        continue

                    transactions.append(
                        ParsedTransaction(
                            description=description,
                            amount=amount,
                            type=txn_type,
                            date=date.to_pydatetime(),
                        )
                    )
                except Exception as row_err:
                    logger.warning(f"Skipping row: {row_err}")
                    continue

            return transactions
        except Exception as e:
            logger.error(f"CSV parse error: {e}")
            raise ValueError(f"Failed to parse CSV: {e}")

    def _find_col(self, columns, variants):
        for col in columns:
            if col in variants:
                return col
        return None


class ExcelParser:
    """Parse Excel (.xlsx, .xls) bank statements."""

    def parse(self, content: bytes) -> list[ParsedTransaction]:
        try:
            import pandas as pd

            df = pd.read_excel(io.BytesIO(content))
            # Reuse CSV logic by converting to CSV
            csv_content = df.to_csv(index=False).encode("utf-8")
            return CSVParser().parse(csv_content)
        except Exception as e:
            logger.error(f"Excel parse error: {e}")
            raise ValueError(f"Failed to parse Excel: {e}")


class ImportService:
    """Orchestrates file import by format detection."""

    def parse_file(self, filename: str, content: bytes) -> list[ParsedTransaction]:
        ext = filename.lower().split(".")[-1]

        if ext in ("ofx", "qfx"):
            return OFXParser().parse(content)
        elif ext == "csv":
            return CSVParser().parse(content)
        elif ext in ("xlsx", "xls"):
            return ExcelParser().parse(content)
        else:
            raise ValueError(f"Unsupported file format: .{ext}")
