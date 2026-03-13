from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd


def _build_match_key(
    date_series: pd.Series,
    amount_series: pd.Series,
    currency_series: pd.Series,
    card_or_ref_series: pd.Series,
    terminal_series: pd.Series,
) -> pd.Series:
    return (
        date_series.astype(str)
        + "|"
        + amount_series.astype(str)
        + "|"
        + currency_series.astype(str)
        + "|"
        + card_or_ref_series.astype(str)
        + "|"
        + terminal_series.astype(str)
    )


def prepare_rpa_for_match(df_rpa: pd.DataFrame) -> pd.DataFrame:
    df = df_rpa.copy()
    df["match_key"] = _build_match_key(
        df["local_date"],
        df["amount_raw"],
        df["currency"],
        df["card_number"],
        df["terminal_id"],
    )
    return df


def prepare_pindodo_for_match(df_pindodo: pd.DataFrame) -> pd.DataFrame:
    df = df_pindodo.copy()
    df["match_key"] = _build_match_key(
        df["transaction_date"],
        df["transaction_amount_raw"],
        df["transaction_currency"],
        df["retrieval_reference_number"],
        df["card_acceptor_terminal_id"],
    )
    return df


def reconcile(df_rpa: pd.DataFrame, df_pindodo: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """
    Perform reconciliation between RpaBank and Pindodo datasets.

    Returns dict with keys:
    - successful
    - rpa_only
    - pindodo_only
    """
    rpa_prepared = prepare_rpa_for_match(df_rpa)
    pindodo_prepared = prepare_pindodo_for_match(df_pindodo)

    successful = rpa_prepared.merge(
        pindodo_prepared,
        on="match_key",
        how="inner",
        suffixes=("_rpa", "_pindodo"),
    )

    rpa_only = rpa_prepared[~rpa_prepared["match_key"].isin(successful["match_key"])]
    pindodo_only = pindodo_prepared[
        ~pindodo_prepared["match_key"].isin(successful["match_key"])
    ]

    return {
        "successful": successful,
        "rpa_only": rpa_only,
        "pindodo_only": pindodo_only,
    }


def export_to_excel(
    result: Dict[str, pd.DataFrame],
    output_path: Path | str,
) -> None:
    """
    Export reconciliation result to a single Excel file with three sheets.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        result["successful"].to_excel(writer, sheet_name="Успешные", index=False)
        result["rpa_only"].to_excel(writer, sheet_name="RpaBank_неуспешные", index=False)
        result["pindodo_only"].to_excel(
            writer,
            sheet_name="Pindodo_неуспешные",
            index=False,
        )

