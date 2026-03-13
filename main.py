from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from src.data_matcher.parsers import parse_pindodo_report, parse_rpa_report
from src.data_matcher.reconcile import export_to_excel, reconcile


def configure_logging(base_dir: Path) -> None:
    logs_dir = base_dir / "logs"
    logs_dir.mkdir(exist_ok=True)

    logger.remove()
    logger.add(sys.stdout, level="INFO")
    logger.add(
        logs_dir / "app.log",
        rotation="1 MB",
        retention=5,
        level="DEBUG",
        encoding="utf-8",
    )


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    configure_logging(base_dir)

    logger.info("Starting reconciliation process")

    rpa_path = base_dir / "RPA" / "RpaBank_report.txt"
    pindodo_path = base_dir / "PINDODO" / "Pindodo_report.txt"

    if not rpa_path.exists():
        logger.error(f"RPA report not found at {rpa_path}")
        return 1

    if not pindodo_path.exists():
        logger.error(f"Pindodo report not found at {pindodo_path}")
        return 1

    logger.info(f"Reading RPA report from {rpa_path}")
    df_rpa = parse_rpa_report(rpa_path)
    logger.info(f"Parsed {len(df_rpa)} rows from RPA report")

    logger.info(f"Reading Pindodo report from {pindodo_path}")
    df_pindodo = parse_pindodo_report(pindodo_path)
    logger.info(f"Parsed {len(df_pindodo)} rows from Pindodo report")

    logger.info("Running reconciliation")
    result = reconcile(df_rpa, df_pindodo)

    output_dir = base_dir / "output"
    output_path = output_dir / "reconciliation_result.xlsx"

    logger.info(f"Exporting reconciliation result to {output_path}")
    export_to_excel(result, output_path)

    logger.info("Finished successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

