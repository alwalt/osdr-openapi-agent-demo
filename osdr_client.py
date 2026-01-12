import requests
import pandas as pd
from io import StringIO

BASE_URL = "https://visualization.osdr.nasa.gov/biodata/api/v2/query/metadata/"


def normalize_regex(value: str) -> str:
    """
    Ensure OSDR-compatible regex format.
    """
    if not value:
        raise ValueError("Empty regex value")

    value = value.strip()
    if value.startswith("/") and value.endswith("/"):
        return value

    return f"/{value}/"


def query_metadata(
    organism_regex: str,
    exclude_strain: str = None,
    include_spaceflight: bool = True,
    format: str = "csv",
) -> pd.DataFrame:
    """
    Query OSDR sample-level metadata.
    """

    params = {
        "study.characteristics.organism": normalize_regex(organism_regex),
        "format": format,
    }

    if exclude_strain:
        params["study.characteristics.strain!"] = exclude_strain

    if include_spaceflight:
        params["study.factor value.spaceflight"] = ""

    response = requests.get(BASE_URL, params=params, timeout=60)
    response.raise_for_status()

    if format == "csv":
        return pd.read_csv(StringIO(response.text))

    raise ValueError(f"Unsupported format: {format}")
