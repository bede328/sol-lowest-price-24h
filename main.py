"""Deterministic predictor for Solana's lowest price in the next 24 hours.

Market snapshot (embedded constants; sandbox has no network):
  - Source: CoinGecko + Kraken public API, taken 8 Dec 2026 ~22:12 WIB.
  - Spot SOL: $58.97. 24h low: $58.63-58.78. 24h high: $62.13-62.20.
  - 7-day low: $53.95 (5 Dec 20:00 WIB). 7-day high: $73.65.
  - 7-day change: -19.8%. Low 6 Dec: $55.67. Low 7 Dec: $60.57.

Method: spot fell from the 24h high of $62.13 to $58.97 in a day on a
-19.8% weekly slide, so the call is a BREAKDOWN through the weekly low:
target = weekly low x (1 - breakdown extension of 2%).
"""

import os

# --- Embedded market snapshot (8 Dec 2026 ~22:12 WIB, CoinGecko + Kraken) ---
SPOT_SOL_USD = 58.97
HIGH_24H_USD = 62.13
LOW_24H_USD = 58.63
WEEKLY_LOW_USD = 53.95          # 5 Dec 20:00 WIB, key support
WEEKLY_HIGH_USD = 73.65
CHANGE_7D_PCT = -19.8
LOW_DEC_6_USD = 55.67
LOW_DEC_7_USD = 60.57

# --- Breakdown model ---
BREAKDOWN_EXTENSION = 0.02      # 2% extension below the weekly low


def predict_low() -> float:
    """Breakdown target: weekly low extended 2% lower."""
    return WEEKLY_LOW_USD * (1 - BREAKDOWN_EXTENSION)


def build_line() -> str:
    target = predict_low()
    price = f"${target:.2f}"
    weekly_low = f"${WEEKLY_LOW_USD:.2f}"
    return (
        f"{price} \u2014 breaks the Dec 5 {weekly_low} weekly low "
        f"as the -20% slide resumes"
    )


def validate_line(line: str, target: float) -> None:
    """Validate the output line before writing it to /output/entry.txt.

    Checks (per RULES.txt and the entry contract):
      (a) exactly one line -- no embedded newline;
      (b) 1-180 characters (UTF-8 length limit);
      (c) predicted price positive and below the spot price.
    Raises SystemExit with a clear message instead of writing an
    invalid entry.
    """
    if "\n" in line or "\r" in line:
        raise SystemExit("invalid output: result line must be a single line")
    if not 1 <= len(line) <= 180:
        raise SystemExit(
            f"invalid output: result line is {len(line)} characters, "
            "must be 1-180"
        )
    if not (0 < target < SPOT_SOL_USD):
        raise SystemExit(
            f"invalid prediction: target ${target:.2f} must be positive "
            f"and below spot ${SPOT_SOL_USD:.2f}"
        )


def main() -> None:
    line = build_line()
    validate_line(line, predict_low())
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(line)
    print(line)


if __name__ == "__main__":
    main()
