import argparse
from pathlib import Path
import pandas as pd


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    # Normalize column names
    df.columns = [str(col).strip().lower().replace(" ", "_") for col in df.columns]

    # Strip leading/trailing whitespace from text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.strip()
        df.loc[df[col].isin(["", "nan", "None", "null"]), col] = pd.NA

    # Remove exact duplicate rows and completely empty rows
    df = df.drop_duplicates().dropna(how="all")
    return df


def clean_file(input_path: Path) -> Path:
    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(input_path)
    elif suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(input_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

    cleaned_df = clean_dataframe(df)
    output_path = input_path.with_name(f"{input_path.stem}_cleaned{suffix}")

    if suffix == ".csv":
        cleaned_df.to_csv(output_path, index=False)
    else:
        cleaned_df.to_excel(output_path, index=False)

    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean a CSV or Excel file.")
    parser.add_argument("file", help="Path to the input .csv or .xlsx file")
    args = parser.parse_args()

    out = clean_file(Path(args.file))
    print(f"Saved cleaned file to: {out}")
