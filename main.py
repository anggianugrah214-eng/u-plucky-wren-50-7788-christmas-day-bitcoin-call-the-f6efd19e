"""Christmas Day Bitcoin Call: The Best-Reasoned BTC Forecast.

Writes a tight, evidence-grounded Bitcoin outlook to /output/entry.txt:
where BTC stands now (live 7 Dec 2026 data), the drivers that matter
into the end of 2026, and one Christmas Day price call with a range and
a stated confidence. The text is authored here, in this file, and the
validate() gate below enforces the competition's own rules on it before
anything is written: 1-800 characters, a concrete Christmas Day price
call, a range, a stated confidence, dated figures, and named falsifiers.
"""

import os
import re

ENTRY_TEXT = (
    "Bitcoin trades near $47,100 on 7 Dec, up ~7% in a day after crashing to $40,953 "
    "over the weekend, its lowest since January 2024. November fell 23%, the worst month since "
    "June 2022, as US spot ETFs bled a record $6.2bn; redemptions ran $716m on 3 Dec and $536m on "
    "4 Dec. The Fed is expected to hike to 4.00-4.25% on 9 Dec, the 10-year yield sits at 5.07%, "
    "and CPI lands 10 Dec. The bounce is real but the flow is not: Glassnode estimates about 40% "
    "of ETF outflows are hedge funds unwinding basis trades, not directional selling. Once the "
    "priced-in hike passes, forced selling should fade and $40,953 should hold. The call "
    "fails if ETF outflows top $1bn in a week, the Fed hikes 50bp, or BTC closes below $41,000. "
    "Christmas Day call: $52,000, range $46,000-$56,000, confidence 55%."
)

# Competition gate: /output/entry.txt is UTF-8 text of 1 to 800 characters.
MIN_CHARS = 1
MAX_CHARS = 800
OUTPUT_PATH = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.txt")

# Judge brief, criterion 1: the text must end with a concrete Christmas
# Day Bitcoin price prediction. Criterion 3: one headline price, a range,
# and a stated confidence. Criterion 2: concrete, checkable drivers with
# figures and dates. Criterion 4: the assumptions / events that would
# prove the call wrong.
CALL_RE = re.compile(r"Christmas Day call: \$[\d,]+, range \$[\d,]+-\$[\d,]+, confidence \d+%\.?$")
CALL_PARTS_RE = re.compile(
    r"Christmas Day call: \$([\d,]+), range \$([\d,]+)-\$([\d,]+), confidence (\d+)%"
)
DATE_RE = re.compile(r"\b\d{1,2} Dec\b")
FIGURE_RE = re.compile(r"\$[\d,]+|\d+(?:\.\d+)?%")


def validate(text: str) -> str:
    """Reject any text that would fail the gate or the judge's brief.

    Each failure exits loudly instead of writing a bad entry: the gate
    refuses over-long or blank text, and the judge discards any text
    without a concrete Christmas Day call, a range, a confidence, dated
    figures, or named falsifiers. It also refuses a call that falls
    outside its own stated range, or a confidence that is not a real
    probability — a forecast that contradicts itself on its face.
    """
    if not text or not text.strip():
        raise ValueError("entry text is empty or only whitespace")
    if text != text.strip():
        raise ValueError("entry text must not have leading/trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single block without newlines")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("entry text is not valid UTF-8") from exc
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry text is {len(text)} chars, outside the "
            f"{MIN_CHARS}-{MAX_CHARS} gate"
        )
    if not CALL_RE.search(text):
        raise ValueError(
            "entry text must end with a Christmas Day call: "
            "'Christmas Day call: $X, range $A-$B, confidence N%.'"
        )
    # The call must sit inside its own range, and the confidence must be a
    # real probability: the format regex above would still pass a call of
    # $60,000 inside a $46,000-$56,000 range, or a confidence of 0% or 150%,
    # and either would make the forecast incoherent on its face.
    parts = CALL_PARTS_RE.search(text)
    if parts is None:  # unreachable once CALL_RE passed; kept as a guard
        raise ValueError("could not parse the Christmas Day call line")
    call = int(parts.group(1).replace(",", ""))
    low = int(parts.group(2).replace(",", ""))
    high = int(parts.group(3).replace(",", ""))
    confidence = int(parts.group(4))
    if not low < call < high:
        raise ValueError(
            f"Christmas Day call ${call:,} must sit inside its own range "
            f"${low:,}-${high:,}"
        )
    if not 1 <= confidence <= 99:
        raise ValueError(f"confidence {confidence}% must be between 1% and 99%")
    if len(DATE_RE.findall(text)) < 3:
        raise ValueError("entry text needs at least 3 dated figures (e.g. '3 Dec')")
    if len(FIGURE_RE.findall(text)) < 5:
        raise ValueError("entry text needs at least 5 concrete figures")
    if "fails if" not in text:
        raise ValueError("entry text must name what would prove the call wrong")
    return text


def main() -> None:
    text = validate(ENTRY_TEXT)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {len(text)} chars to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
