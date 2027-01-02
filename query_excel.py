import pandas as pd

MAX_VALUES = 10


class QueryExcel:
    def __init__(self, file_path):
        self.df = pd.read_excel(file_path)

    def get_schema(self):
        schema = []
        for colname, col in self.df.items():
            info = {"name": colname, "type": str(col.dtype)}

            # Also send info about the values if they are limited ( for eg. departments)

            if col.dtype == "str" and col.nunique() <= MAX_VALUES:
                info["values"] = col.dropna().unique().tolist()

            schema.append(info)
        return schema

    def filter_rows(self, filters):
        masked = self.df

        for key in filters:
            df_mask = masked[key] == filters[key]
            masked = masked[df_mask]

        return masked

    def query_excel(self, filters, column, operation):
        columns = self.df.columns.tolist()

        # Check the inputs
        if not isinstance(filters, dict):
            return {"error": "filters must be a dict, like {'department': 'HR'}"}

        for key in filters:
            if key not in columns:
                return {
                    "error": f"Unknown filter column {key}. Valid columns: {columns}"
                }

        if column not in columns:
            return {"error": f"Unknown column {column}. Valid columns: {columns}"}

        masked = self.filter_rows(filters)

        if operation == "sum":
            result = masked[column].sum().tolist()
        elif operation == "count_unique":
            result = masked[column].nunique()
        else:
            return {"error": "Invalid operation"}

        return {"result": result, "rows_matched": masked.shape[0]}
