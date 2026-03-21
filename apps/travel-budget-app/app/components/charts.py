import pandas as pd
import plotly.express as px


class Charts:
    @staticmethod
    def cumulative_expense_chart(df: pd.DataFrame):
        if df.empty:
            return None
        return px.line(df, x="date", y="cumulative_eur", markers=True, title="Cumulative Expenses (€)")

    @staticmethod
    def bar_chart(df: pd.DataFrame, x: str, y: str, title: str):
        if df.empty:
            return None
        return px.bar(df, x=x, y=y, title=title)
