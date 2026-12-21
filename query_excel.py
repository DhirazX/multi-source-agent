import pandas as pd

FILE_PATH = "excel/leave_records.xlsx"

# Fetch data
df = pd.read_excel(FILE_PATH)


def get_schema():
    return {
        "columns": df.columns.tolist(),
        "departments": df["department"].unique().tolist(),
        "leave_type": df["leave_type"].unique().tolist(),
    }


def filter_rows(filters):
    masked = df

    for key in filters:
        df_mask = masked[key] == filters[key]
        masked = masked[df_mask]

    return masked


def query_excel(filters, column, operation):
    columns = df.columns.tolist()

    # Check the inputs
    if not isinstance(filters, dict):
        return {"error": "filters must be a dict, like {'department': 'HR'}"}

    for key in filters:
        if key not in columns:
            return {"error": f"Unknown filter column {key}. Valid columns: {columns}"}

    if column not in columns:
        return {"error": f"Unknown column {column}. Valid columns: {columns}"}

    masked = filter_rows(filters)

    if operation == "sum":
        result = masked[column].sum().tolist()
    elif operation == "count_unique":
        result = masked[column].nunique()
    else:
        return {"error": "Invalid operation"}

    return {"result": result, "rows_matched": masked.shape[0]}


if __name__ == "__main__":
    # print(get_schema())
    # print(filter_rows({"name": "Asha Menon", "leave_type": "Bereavement"}))
    eng = {"department": "Engineering"}
    print(query_excel(eng, "days_used", "sum"))  # result 338.5, rows_matched 146
    print(query_excel(eng, "employee_id", "count_unique"))
    print(query_excel({"department": "whatevertf"}, "days_used", "sum"))
