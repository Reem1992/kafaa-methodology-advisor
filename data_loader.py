import pandas as pd
from config import REQUIRED_COLUMNS, OPTIONAL_COLUMNS

def load_methodologies(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    df.columns = [str(col).strip() for col in df.columns]

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in CSV: {missing}")

    for col in OPTIONAL_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    text_cols = REQUIRED_COLUMNS + OPTIONAL_COLUMNS
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    df["Slide"] = df["Slide"].astype(str).str.strip()

    df = df[
        ~(
            (df["Name"] == "") &
            (df["Name in Arabic"] == "")
        )
    ].copy()

    return df


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    issues = []

    if df.empty:
        issues.append("CSV is empty.")

    for idx, row in df.iterrows():
        if not row["Name"] and not row["Name in Arabic"]:
            issues.append(f"Row {idx + 2}: both English and Arabic names are empty.")

        if not row["Slide"]:
            issues.append(f"Row {idx + 2}: missing Slide.")

        if not row["Product"]:
            issues.append(f"Row {idx + 2}: missing Product.")

        if not row["Keywords_EN"] and not row["Keywords_AR"]:
            issues.append(f"Row {idx + 2}: both keyword columns are empty.")

        if not row["Steps"]:
            issues.append(f"Row {idx + 2}: missing Steps.")

    return issues