from datetime import datetime

import pdfplumber
import pandas as pd


def get_table() -> pd.DataFrame:
    raw_rows = []

    with pdfplumber.open("testes2.pdf") as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    if (len(row) < 4) or (row[3] is None or row[3] == ""):
                        continue
                    raw_rows.append(row)

    schedule_df = pd.DataFrame(raw_rows[1:], columns=raw_rows[0])

    schedule_df.columns = schedule_df.columns.str.replace("\\+n|\r|\n", " ", regex=True)
    schedule_df = schedule_df.replace("\\+n|\r|\n", " ", regex=True)

    schedule_df["Inicio"] = pd.to_datetime(
        schedule_df["Inicio"], format="%d/%m/%y", errors="coerce"
    )
    schedule_df["Fim"] = pd.to_datetime(
        schedule_df["Fim"], format="%d/%m/%y", errors="coerce"
    )
    schedule_df = schedule_df.dropna(subset=["Inicio", "Fim"])

    return schedule_df


SCHEDULE_DF = get_table()


def get_week_by_date(schedule_df: pd.DataFrame, query_date=None):
    if query_date is None:
        query_date = pd.Timestamp.today()

    query_date = pd.Timestamp(query_date).normalize()
    query_week = schedule_df[
        (schedule_df["Inicio"] <= query_date) & (query_date <= schedule_df["Fim"])
    ]

    if query_week.empty:
        return None
    return query_week.to_dict("records")[0]


def format_message(week_dict: dict | None):
    if week_dict is None:
        return "Não há designação para essa semana. Em caso de erro, entre em contato"

    start_date = week_dict["Inicio"].strftime("%d/%m/%y")
    end_date = week_dict["Fim"].strftime("%d/%m/%y")

    return (
        f"Designações da semana: {start_date} até {end_date}\n\n"
        f"Indicador de Auditório: {week_dict['Auditorio']}\n"
        f"Indicadores de Entrada: {week_dict['Entrada']}\n"
        f"Som: {week_dict['Som']}\n\n"
        "Mensagem automática. Se não puder cumprir sua designação, avise com antecedência."
    )


def get_this_week_designation(date: datetime | None = None):
    return format_message(get_week_by_date(schedule_df=SCHEDULE_DF, query_date=date))
