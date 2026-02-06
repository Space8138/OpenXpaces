from dataclasses import dataclass
from datetime import date
import re
from typing import Any, Optional

from dateutil import parser as date_parser


LEASE_TYPES = {"NNN", "GROSS", "MODIFIED", "UNKNOWN"}


@dataclass
class NormalizedDeal:
    tenant_name: str
    street: str
    city: str
    state: str
    zip: Optional[str]
    size_sqft: int
    rent_psf: float
    lease_type: str
    lease_start_date: Optional[date]
    lease_term_months: Optional[int]
    data_source: Optional[str]


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def extract_first(raw: dict, keys: list[str]) -> Any:
    for key in keys:
        if key in raw and raw[key] not in (None, ""):
            return raw[key]
    return None


_US_STATE_NAME_TO_ABBR = {
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "district of columbia": "DC",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
}
_CA_PROVINCE_NAME_TO_ABBR = {
    "alberta": "AB",
    "british columbia": "BC",
    "manitoba": "MB",
    "new brunswick": "NB",
    "newfoundland and labrador": "NL",
    "northwest territories": "NT",
    "nova scotia": "NS",
    "nunavut": "NU",
    "ontario": "ON",
    "prince edward island": "PE",
    "quebec": "QC",
    "saskatchewan": "SK",
    "yukon": "YT",
}
_STATE_NAME_LOOKUP = sorted(
    list(_US_STATE_NAME_TO_ABBR.keys()) + list(_CA_PROVINCE_NAME_TO_ABBR.keys()),
    key=len,
    reverse=True,
)


def normalize_state(value: Any) -> str:
    state = normalize_text(value)
    if not state:
        return ""
    letters_only = re.sub(r"[^A-Za-z]", "", state)
    if len(letters_only) == 2 and letters_only.isalpha():
        return letters_only.upper()
    name_key = " ".join(re.sub(r"[^A-Za-z]", " ", state).lower().split())
    if name_key in _US_STATE_NAME_TO_ABBR:
        return _US_STATE_NAME_TO_ABBR[name_key]
    if name_key in _CA_PROVINCE_NAME_TO_ABBR:
        return _CA_PROVINCE_NAME_TO_ABBR[name_key]
    return state.strip().upper()


_STATE_ZIP_RE = re.compile(r"\b([A-Za-z]{2})\s*(\d{5}(?:-\d{4})?)?\s*$")
_CANADA_POSTAL_RE = re.compile(r"\b([A-Za-z]\d[A-Za-z][ -]?\d[A-Za-z]\d)\b$", re.IGNORECASE)
_UK_POSTAL_RE = re.compile(r"\b([A-Za-z]{1,2}\d[A-Za-z\d]?\s*\d[A-Za-z]{2})\b$", re.IGNORECASE)
_AU_NZ_POSTAL_RE = re.compile(r"\b(\d{4})\b$")
_STREET_SUFFIXES = {
    "st", "street", "ave", "avenue", "rd", "road", "blvd", "boulevard",
    "ln", "lane", "dr", "drive", "ct", "court", "pl", "place", "way",
    "pkwy", "parkway", "hwy", "highway", "cir", "circle", "trl", "trail",
    "ter", "terrace", "sq", "square",
}
_COUNTRY_TOKENS = {
    "us", "usa", "united states", "united states of america",
    "canada", "uk", "united kingdom", "england", "scotland", "wales",
    "ireland", "australia", "new zealand", "nz",
    "mexico", "india",
}


def _extract_postal(text: str) -> tuple[str, str]:
    stripped = text.strip()
    match = re.search(r"\b(\d{5}(?:-\d{4})?)\b$", stripped)
    if match:
        postal = match.group(1)
        remainder = stripped[:match.start()].strip(", ").strip()
        return postal, remainder
    for pattern in (_CANADA_POSTAL_RE, _UK_POSTAL_RE):
        match = pattern.search(stripped)
        if match:
            postal = " ".join(match.group(1).upper().split())
            remainder = stripped[:match.start()].strip(", ").strip()
            return postal, remainder
    match = _AU_NZ_POSTAL_RE.search(stripped)
    if match:
        postal = match.group(1)
        remainder = stripped[:match.start()].strip(", ").strip()
        return postal, remainder
    return "", stripped


def _strip_country(text: str) -> str:
    if not text:
        return text
    parts = [part.strip() for part in text.split(",") if part.strip()]
    if parts and parts[-1].lower() in _COUNTRY_TOKENS:
        return ", ".join(parts[:-1]).strip()
    lowered = text.lower().strip()
    for token in sorted(_COUNTRY_TOKENS, key=len, reverse=True):
        if lowered.endswith(token):
            idx = lowered.rfind(token)
            if idx == 0 or lowered[idx - 1].isspace() or lowered[idx - 1] in ",;":
                return text[:idx].strip(",; ").strip()
    return text


def _extract_state_zip(text: str) -> tuple[str, str, str]:
    cleaned = _strip_country(text)
    postal, remainder = _extract_postal(cleaned)
    remainder = remainder.strip(", ").strip()
    if not remainder:
        return "", postal, ""
    match = _STATE_ZIP_RE.search(remainder)
    if match:
        state = normalize_state(match.group(1))
        remainder = remainder[:match.start()].strip(", ").strip()
        return state, postal, remainder
    lower = remainder.lower()
    for name in _STATE_NAME_LOOKUP:
        if lower.endswith(name):
            start = len(lower) - len(name)
            if start == 0 or lower[start - 1].isspace():
                state = normalize_state(name)
                remainder = remainder[:start].strip(", ").strip()
                return state, postal, remainder
    return "", postal, remainder


def _split_street_city(text: str) -> tuple[str, str]:
    if not text:
        return "", ""
    tokens = text.split()
    suffix_idx = -1
    for idx, token in enumerate(tokens):
        cleaned = token.lower().strip(".")
        if cleaned in _STREET_SUFFIXES:
            suffix_idx = idx
    if 0 <= suffix_idx < len(tokens) - 1:
        street = " ".join(tokens[: suffix_idx + 1])
        city = " ".join(tokens[suffix_idx + 1 :])
        return street, city
    if not any(char.isdigit() for char in text):
        return "", text
    if tokens and tokens[0].isdigit() and len(tokens) >= 3:
        street = " ".join(tokens[:-1])
        city = tokens[-1]
        return street, city
    return text, ""


def parse_address(value: Any) -> tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
    if value is None:
        return None, None, None, None
    text = normalize_text(value)
    if not text:
        return None, None, None, None
    text = " ".join(text.split())
    text = _strip_country(text)
    parts = [part.strip() for part in text.split(",") if part.strip()]

    if len(parts) >= 3:
        street = parts[0]
        city = parts[1]
        state, zip_code, remainder = _extract_state_zip(" ".join(parts[2:]))
        if not state and remainder:
            state = normalize_state(remainder)
        return street, city, state, zip_code

    if len(parts) == 2:
        street = parts[0]
        state, zip_code, remainder = _extract_state_zip(parts[1])
        if remainder and (state or zip_code):
            city = remainder
        else:
            city = parts[1]
        return street, city, state, zip_code

    state, zip_code, remainder = _extract_state_zip(parts[0])
    if state or zip_code:
        street, city = _split_street_city(remainder)
        return street, city, state, zip_code

    return parts[0], "", "", ""


def parse_size(value: Any) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(round(value))
    text = normalize_text(value).lower().replace(",", "")
    if not text:
        return None
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", text)
    if not match:
        return None
    number = float(match.group(1))
    if "k" in text and number < 1000:
        number *= 1000
    return int(round(number))


def _rent_from_plain(number: float, size_sqft: Optional[int]) -> Optional[float]:
    if number <= 0:
        return None
    if number <= 300:
        return float(number)
    if size_sqft and size_sqft > 0:
        return float(number * 12 / size_sqft)
    return None


def parse_rent_psf(value: Any, size_sqft: Optional[int]) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return _rent_from_plain(float(value), size_sqft)
    text = normalize_text(value).lower().replace(",", "")
    if not text:
        return None
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", text)
    if not match:
        return None
    number = float(match.group(1))
    if "/sf" in text or "psf" in text or "per sf" in text or "per square" in text:
        return number
    if "/mo" in text or "per month" in text or "monthly" in text or "mo" in text:
        if size_sqft and size_sqft > 0:
            return number * 12 / size_sqft
        return None
    if "/yr" in text or "per year" in text or "annual" in text:
        if size_sqft and size_sqft > 0:
            return number / size_sqft
        return None
    return _rent_from_plain(number, size_sqft)


def parse_lease_term(value: Any) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(round(value))
    text = normalize_text(value).lower()
    if not text:
        return None
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", text)
    if not match:
        return None
    number = float(match.group(1))
    if "year" in text or "yr" in text:
        return int(round(number * 12))
    return int(round(number))


def parse_date(value: Any) -> Optional[date]:
    if value is None:
        return None
    text = normalize_text(value)
    if not text:
        return None
    try:
        return date_parser.parse(text, fuzzy=True).date()
    except Exception:
        return None


def normalize_lease_type(value: Any) -> str:
    if value is None:
        return "UNKNOWN"
    text = normalize_text(value).lower()
    if not text:
        return "UNKNOWN"
    if "nnn" in text or "triple net" in text or "triple-net" in text or text in {"net", "net net"}:
        return "NNN"
    if "gross" in text:
        return "GROSS"
    if "modified" in text or text.startswith("mod"):
        return "MODIFIED"
    return "UNKNOWN"


def normalize_deal(raw: dict) -> tuple[Optional[NormalizedDeal], list[str]]:
    errors: list[str] = []

    tenant_name = normalize_text(
        extract_first(raw, ["tenant", "tenant_name", "tenantName", "company", "occupier", "lessee"])
    )
    if not tenant_name:
        errors.append("Missing tenant name")

    street = normalize_text(extract_first(raw, ["street", "address1", "address_line1"]))
    city = normalize_text(extract_first(raw, ["city", "town"]))
    state = normalize_state(extract_first(raw, ["state", "province", "region"]))
    zip_code = normalize_text(extract_first(raw, ["zip", "zipcode", "postal_code", "postalCode"]))

    if not street or not city or not state:
        parsed_street, parsed_city, parsed_state, parsed_zip = parse_address(
            extract_first(raw, ["full_address", "address", "location"])
        )
        street = street or normalize_text(parsed_street) or ""
        city = city or normalize_text(parsed_city) or ""
        state = state or normalize_state(parsed_state) or ""
        zip_code = zip_code or normalize_text(parsed_zip) or ""

    size_sqft = parse_size(extract_first(raw, ["size", "size_sqft", "square_feet", "sf", "sqft"]))
    if not size_sqft or size_sqft <= 0:
        errors.append("Missing or invalid size")

    rent_psf = parse_rent_psf(extract_first(raw, ["rent", "rent_psf", "rate", "price"]), size_sqft)
    if rent_psf is None or rent_psf <= 0:
        errors.append("Missing or invalid rent")

    lease_type = normalize_lease_type(extract_first(raw, ["lease_type", "leaseType", "lease"]))
    lease_start_date = parse_date(extract_first(raw, ["lease_start", "start_date", "lease_start_date", "start"]))
    lease_term_months = parse_lease_term(extract_first(raw, ["lease_term", "term_months", "term", "lease_term_months"]))
    data_source = normalize_text(extract_first(raw, ["source", "data_source", "provider"]))

    if errors:
        return None, errors

    return (
        NormalizedDeal(
            tenant_name=tenant_name,
            street=street or "",
            city=city or "",
            state=state or "",
            zip=zip_code or "",
            size_sqft=size_sqft,
            rent_psf=float(round(rent_psf, 4)),
            lease_type=lease_type,
            lease_start_date=lease_start_date,
            lease_term_months=lease_term_months,
            data_source=data_source or None,
        ),
        [],
    )
