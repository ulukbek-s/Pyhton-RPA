from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

import pandas as pd


RPA_LINE_PATTERN = re.compile(
    r"""
    ^\s*
    (?P<number>\d+)\s+
    (?P<index>\d+)\s+
    (?P<local_datetime>\d{8})id(?P<transaction_id>\d+)\s+
    (?P<amount>\d+\.\d{2})
    (?P<currency>[A-Z]{3})
    (?P<card_number>\d+)\s+
    (?P<terminal_id>\d+)
    \s*$
    """,
    re.VERBOSE,
)


def parse_rpa_report(path: Path | str) -> pd.DataFrame:
    """
    Parse RpaBank_report.txt into a DataFrame.

    Expected columns in result:
    - number
    - index
    - local_datetime (raw 8-digit date YYYYMMDD)
    - local_date (normalized date YYYY-MM-DD)
    - transaction_id
    - amount_raw (string as in source)
    - currency
    - card_number
    - terminal_id
    """
    path = Path(path)
    records: List[Dict[str, str]] = []

    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue

            match = RPA_LINE_PATTERN.match(line)
            if not match:
                # Skip lines that do not look like data rows
                continue

            gd = match.groupdict()
            local_datetime = gd["local_datetime"]
            local_date = f"{local_datetime[0:4]}-{local_datetime[4:6]}-{local_datetime[6:8]}"

            records.append(
                {
                    "number": int(gd["number"]),
                    "index": int(gd["index"]),
                    "local_datetime": local_datetime,
                    "local_date": local_date,
                    "transaction_id": gd["transaction_id"],
                    "amount_raw": gd["amount"],
                    "currency": gd["currency"],
                    "card_number": gd["card_number"],
                    "terminal_id": gd["terminal_id"],
                }
            )

    df = pd.DataFrame.from_records(records)
    return df


def _flush_pindodo_block(block: Dict[str, str], rows: List[Dict[str, str]]) -> None:
    if not block:
        return

    # Normalize keys we care about
    transaction_date = block.get("Transaction Date", "")
    transaction_amount = block.get("Transaction Amount", "")
    transaction_currency = block.get("Transaction Currency", "")
    retrieval_reference_number = block.get("Retrieval Reference Number", "")
    terminal_id = block.get("Card Acceptor Terminal ID", "")
    local_trx_dt = block.get("Local Transaction Date and Time", "")

    # Ignore summary / total blocks that do not contain transaction essentials
    if not (transaction_date and transaction_amount and transaction_currency and retrieval_reference_number and terminal_id):
        return

    rows.append(
        {
            "local_transaction_datetime": local_trx_dt,
            "transaction_date": transaction_date,
            "transaction_amount_raw": transaction_amount,
            "transaction_currency": transaction_currency,
            "retrieval_reference_number": retrieval_reference_number,
            "card_acceptor_terminal_id": terminal_id,
        }
    )


def parse_pindodo_report(path: Path | str) -> pd.DataFrame:
    """
    Parse Pindodo_report.txt into a DataFrame.

    The source file is a vertical report where each transaction is
    represented as a block of "Description  Value" lines separated by
    dashed separators.
    """
    path = Path(path)
    rows: List[Dict[str, str]] = []
    current_block: Dict[str, str] = {}

    with path.open(encoding="utf-8") as f:
        # Skip header lines until we reach the actual data blocks
        for raw_line in f:
            line = raw_line.rstrip("\n")

            if not line.strip():
                continue

            # Separator between blocks
            if set(line.strip()) == {"-"}:
                _flush_pindodo_block(current_block, rows)
                current_block = {}
                continue

            # Header line with "Description   Value" can be skipped
            if "Description" in line and "Value" in line:
                continue

            # Lines like "2025-06-26, EUR" (day header) do not influence individual records
            if re.match(r"\d{4}-\d{2}-\d{2},\s*[A-Z]{3}", line.strip()):
                continue

            # For data lines, split into description and value using multiple spaces as delimiter
            parts = re.split(r"\s{2,}", line.strip())
            if len(parts) < 2:
                continue

            description, value = parts[0].strip(), parts[1].strip()
            if description:
                current_block[description] = value

        # Process last block
        _flush_pindodo_block(current_block, rows)

    df = pd.DataFrame.from_records(rows)
    return df

