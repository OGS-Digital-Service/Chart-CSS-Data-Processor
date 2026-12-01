import json
import os

INPUT_PATH = "../_data/_regCounts.json"

# Configure these to match your JSON.
VALUE_FIELD = "value"
DISPLAY_NAME_FIELD = "display_name"


def load_chart_rows(data):
    """Convert supported JSON shapes into a list of chart rows."""
    # Handle the earlier shape: [ { "fees_fines": {...}, ... } ]
    if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict):
        data = data[0]

    # Handle keyed records: { "fees_fines": {...}, ... }
    if isinstance(data, dict):
        rows = []
        for key, item in data.items():
            if not isinstance(item, dict):
                continue

            rows.append({
                "display_name": item.get(DISPLAY_NAME_FIELD, key),
                "graphValue": item.get(VALUE_FIELD, 0),
            })
        return rows

    # Handle a standard list of records: [{ "name": "...", "value": 123 }, ...]
    if isinstance(data, list):
        return [
            {
                "display_name": item.get(DISPLAY_NAME_FIELD, ""),
                "graphValue": item.get(VALUE_FIELD, 0),
            }
            for item in data
            if isinstance(item, dict)
        ]

    raise ValueError("Expected a JSON object or list of objects.")


def safe_clean_val(item):
    """Convert a value to float; return 0.0 if invalid."""
    try:
        raw_val = str(item.get("graphValue", "0"))
        clean_str = "".join(c for c in raw_val if c.isdigit() or c == ".")
        return float(clean_str) if clean_str else 0.0
    except (ValueError, TypeError, AttributeError):
        return 0.0


def process_file(input_path):
    if not os.path.exists(input_path):
        print(f"Error: The file '{input_path}' was not found.")
        return

    try:
        with open(input_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        rows = load_chart_rows(data)
    except json.JSONDecodeError:
        print(f"Error: '{input_path}' is not a valid JSON file.")
        return
    except (ValueError, TypeError) as error:
        print(f"Error: {error}")
        return

    numeric_values = [safe_clean_val(row) for row in rows]
    denominator = max(numeric_values, default=0)

    new_dataset = []
    for row in rows:
        current_num = safe_clean_val(row)
        new_dataset.append({
            "display_name": row["display_name"],
            "graphValue": current_num,
            "relative_value": round(current_num / denominator, 4)
                if denominator > 0 else 0.0,
        })

    file_root, file_ext = os.path.splitext(input_path)
    output_path = f"{file_root}-barChart{file_ext}"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(new_dataset, file, indent=4)

    print(f"Processed data saved to: {output_path}")


if __name__ == "__main__":
    process_file(INPUT_PATH)
