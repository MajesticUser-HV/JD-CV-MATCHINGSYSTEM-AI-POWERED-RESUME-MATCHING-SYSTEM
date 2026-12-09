from datetime import datetime
import re

MONTH_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12
}

def _parse_single_date(text: str):
    if not text:
        return None

    text = text.lower()

    if "present" in text or "current" in text:
        return datetime.today()

    # Jan 2019 / Feb 2020
    m = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\s+(\d{4})", text)
    if m:
        return datetime(int(m.group(2)), MONTH_MAP[m.group(1)], 1)

    # 2021
    y = re.search(r"\b(19\d{2}|20\d{2})\b", text)
    if y:
        return datetime(int(y.group(1)), 1, 1)

    return None


def parse_date_range(text: str):
    """
    Extract start & end date from:
    'Aug 2021 – Present'
    '2019 - 2022'
    'Feb 2020 to Jun 2022'
    """
    if not text:
        return None, None

    parts = re.split(r"[-–to]+", text.lower())
    dates = []

    for part in parts:
        d = _parse_single_date(part)
        if d:
            dates.append(d)

    if not dates:
        return None, None

    if len(dates) == 1:
        return dates[0], datetime.today()

    return dates[0], dates[-1]


def calculate_experience_years(experiences: list) -> float:
    total_months = 0

    for exp in experiences:
        start, end = parse_date_range(
            f"{exp.get('start_date', '')} {exp.get('end_date', '')}"
        )

        if not start or not end:
            continue

        months = (end.year - start.year) * 12 + (end.month - start.month)
        if months > 0:
            total_months += months

    return round(total_months / 12, 2)
