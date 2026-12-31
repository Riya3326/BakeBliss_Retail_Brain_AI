
import pandas as pd
import re
from pathlib import Path
from copy import deepcopy

# ==========================================================
# BAKE BLISS - BUSINESS QUESTION ANALYSER
# ==========================================================

FILE_PATH = Path(__file__).with_name("Bake_Bliss.xlsx")
SHEET_NAME = "CLEAN_Transactions"

STORE_NAMES = {
    "S01": "Bake Bliss College Road",
    "S02": "Bake Bliss Green Park"
}

MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12
}


# ==========================================================
# 1. LOAD DATA
# ==========================================================

def load_data():

    if not FILE_PATH.exists():
        raise FileNotFoundError(
            "Bake_Bliss.xlsx was not found in the project folder."
        )

    data = pd.read_excel(
        FILE_PATH,
        sheet_name=SHEET_NAME
    )

    print("\nDataset loaded successfully!")
    print("Total records:", len(data))

    return data


# ==========================================================
# 2. IDENTIFY WORKBOOK COLUMNS
# ==========================================================

def normalise(value):
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower()
    )


def find_column(data, possible_names):

    available = {
        normalise(col): col
        for col in data.columns
    }

    for name in possible_names:

        key = normalise(name)

        if key in available:
            return available[key]

    return None


def identify_columns(data):

    return {
        "date": find_column(data, ["Date"]),
        "store": find_column(data, ["Store_ID"]),
        "store_name": find_column(data, ["Store_Name"]),
        "product": find_column(data, ["Product_Name"]),
        "category": find_column(data, ["Category"]),
        "quantity": find_column(data, ["Qty"]),
        "net": find_column(data, ["Net_Amount"]),
        "gross": find_column(data, ["Gross_Amount"]),
        "discount": find_column(data, ["Discount"]),
        "event": find_column(data, ["Event_Tag"]),
        "channel": find_column(data, ["Channel"]),
        "payment": find_column(data, ["Payment_Method"]),
        "order_type": find_column(data, ["Order_Type"]),
        "week": find_column(data, ["Weeks"]),
        "order_id": find_column(data, ["Order_ID"])
    }


# ==========================================================
# 3. PREPARE DATA
# ==========================================================

def prepare_data(original_data):

    data = original_data.copy()
    columns = identify_columns(data)

    numeric_fields = [
        "net", "gross", "discount", "quantity"
    ]

    for field in numeric_fields:

        col = columns[field]

        if col:
            data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

    if columns["date"]:

        data[columns["date"]] = pd.to_datetime(
            data[columns["date"]],
            errors="coerce"
        )

    return data, columns


# ==========================================================
# 4. UNDERSTAND MONTH AND DATE
# ==========================================================

def detect_month(question):

    q = question.lower()

    for name, number in MONTHS.items():

        if re.search(r"\b" + name + r"\b", q):
            return number, pd.Timestamp(
                year=2025,
                month=number,
                day=1
            ).strftime("%B")

    return None, None


def apply_date_filters(question, data, columns):

    date_col = columns["date"]

    if not date_col:
        return data

    q = question.lower()
    result = data.copy()

    month_number, month_name = detect_month(q)

    # Month filter
    if month_number:

        result = result[
            result[date_col].dt.month == month_number
        ]

        print("Month:", month_name)

    # Year filter
    year_match = re.search(r"\b(20\d{2})\b", q)

    if year_match:

        year = int(year_match.group(1))

        result = result[
            result[date_col].dt.year == year
        ]

        print("Year:", year)

    # Specific date: YYYY-MM-DD
    iso_match = re.search(
        r"\b(20\d{2}-\d{1,2}-\d{1,2})\b",
        q
    )

    if iso_match:

        selected_date = pd.to_datetime(
            iso_match.group(1),
            errors="coerce"
        )

        if pd.notna(selected_date):

            result = result[
                result[date_col].dt.date
                == selected_date.date()
            ]

            print("Date:", selected_date.date())

    # Specific day such as 5 Dec or Dec 5
    if not iso_match:

        day_match = re.search(
            r"\b(\d{1,2})\s+"
            r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)"
            r"[a-z]*\b",
            q
        )

        if day_match:

            day = int(day_match.group(1))
            month = MONTHS[day_match.group(2)]

            result = result[
                (result[date_col].dt.day == day)
                & (result[date_col].dt.month == month)
            ]

            print("Specific date:", day, month)

    # Date range
    range_match = re.search(
        r"between\s+"
        r"(\d{4}-\d{2}-\d{2})\s+and\s+"
        r"(\d{4}-\d{2}-\d{2})",
        q
    )

    if range_match:

        start = pd.to_datetime(range_match.group(1))
        end = pd.to_datetime(range_match.group(2))

        result = result[
            result[date_col].between(start, end)
        ]

        print("Date range:", start.date(), "to", end.date())

    return result


# ==========================================================
# 5. APPLY STORE AND WEEK FILTERS
# ==========================================================

def apply_basic_filters(question, data, columns):

    result = data.copy()
    q = question.lower()

    print("\nFILTERS APPLIED")
    print("-" * 45)

    # Store
    store_match = re.search(r"\bs0[12]\b", q)

    if store_match and columns["store"]:

        store_id = store_match.group().upper()

        result = result[
            result[columns["store"]].astype(str).str.upper()
            == store_id
        ]

        print("Store:", STORE_NAMES.get(store_id, store_id))

    else:
        print("Store: All stores")

    # Week
    week_match = re.search(r"\bweek\s*(\d+)\b", q)

    if week_match and columns["week"]:

        week_name = "Week " + week_match.group(1)

        result = result[
            result[columns["week"]].astype(str).str.lower()
            == week_name.lower()
        ]

        print("Week:", week_name)

    else:
        print("Week: All weeks")

    # Date filters
    result = apply_date_filters(
        question,
        result,
        columns
    )

    print("Records after filtering:", len(result))

    return result


# ==========================================================
# 6. APPLY CATEGORY AND OTHER VALUE FILTERS
# ==========================================================

def apply_value_filters(question, data, columns, group_fields):

    result = data.copy()
    q = question.lower()

    filter_fields = [
        "product",
        "category",
        "channel",
        "payment",
        "order_type",
        "event"
    ]

    for field in filter_fields:

        col = columns[field]

        if not col or field in group_fields:
            continue

        values = (
            result[col]
            .dropna()
            .astype(str)
            .unique()
        )

        for value in values:

            value_text = str(value).strip()

            if len(value_text) < 2:
                continue

            if value_text.lower() in q:

                result = result[
                    result[col].astype(str).str.lower()
                    == value_text.lower()
                ]

                print(field.title() + ":", value_text)
                break

    return result


# ==========================================================
# 7. UNDERSTAND WHAT THE USER WANTS TO ANALYSE
# ==========================================================

def detect_dimensions(question):

    q = question.lower()

    dimensions = []

    dimension_words = {
        "product": [
            "product", "products", "item", "items",
            "bestseller", "best seller"
        ],
        "store": [
            "store", "stores", "shop", "shops",
            "branch", "branches", "location"
        ],
        "date": [
            "date", "day", "daily", "on which day",
            "which date"
        ],
        "week": [
            "week", "weekly"
        ],
        "category": [
            "category", "categories"
        ],
        "channel": [
            "channel", "online", "walk-in", "walk in"
        ],
        "payment": [
            "payment", "cash", "upi", "card"
        ],
        "order_type": [
            "order type", "regular", "event order"
        ],
        "event": [
            "event", "festival", "occasion"
        ]
    }

    for dimension, words in dimension_words.items():

        if any(word in q for word in words):

            dimensions.append(dimension)

    # If a date is requested, date becomes the main dimension
    if "date" in dimensions:
        dimensions.remove("date")
        dimensions.insert(0, "date")

    # If no dimension is recognised
    if not dimensions:
        dimensions = ["product"]

    return dimensions


# ==========================================================
# 8. UNDERSTAND WHICH VALUE TO CALCULATE
# ==========================================================

def detect_metric(question):

    q = question.lower()

    if any(word in q for word in [
        "quantity", "units", "number of items",
        "most units", "least units", "pieces sold"
    ]):

        return "quantity"

    if any(word in q for word in [
        "discount", "discount amount"
    ]):

        return "discount"

    if any(word in q for word in [
        "gross", "before discount"
    ]):

        return "gross"

    if any(word in q for word in [
        "transaction", "transactions",
        "number of orders", "order count"
    ]):

        return "transactions"

    return "net"


# ==========================================================
# 9. UNDERSTAND HIGHEST OR LOWEST
# ==========================================================

def detect_direction(question):

    q = question.lower()

    lowest_words = [
        "lowest", "least", "minimum",
        "smallest", "less", "lower",
        "worst", "fewest", "weakest",
        "poor", "poorest"
    ]

    highest_words = [
        "highest", "most", "maximum",
        "largest", "more", "higher",
        "best", "top", "greatest",
        "maximum", "strongest"
    ]

    # Check lowest first to prevent "less" being
    # interpreted as a highest-sales request.
    if any(word in q.split() for word in lowest_words):
        return "lowest"

    if any(word in q.split() for word in highest_words):
        return "highest"

    return "highest"


# ==========================================================
# 10. DETECT HOW MANY RESULTS TO DISPLAY
# ==========================================================

def detect_top_count(question):

    match = re.search(r"\btop\s+(\d+)\b", question.lower())

    if match:
        return int(match.group(1))

    return 1


def wants_all_results(question):

    q = question.lower()

    words = [
        "all", "every", "list",
        "compare", "comparison",
        "show each", "show all",
        "breakdown"
    ]

    return any(word in q for word in words)


# ==========================================================
# 11. FORMAT GROUP NAMES
# ==========================================================

def display_name(field, value):

    if field == "store":

        store_id = str(value).strip().upper()

        return STORE_NAMES.get(store_id, str(value))

    if field == "date":

        return pd.Timestamp(value).strftime("%d %B %Y")

    return str(value)


# ==========================================================
# 12. DISPLAY RESULTS
# ==========================================================

def display_results(
    grouped,
    dimensions,
    metric,
    direction,
    question
):

    if grouped.empty:
        return "No matching records were found."

    ascending = direction == "lowest"

    grouped = grouped.sort_values(
        "Amount",
        ascending=ascending
    )

    print("\nRESULT")
    print("=" * 55)

    if wants_all_results(question):

        selected = grouped

    else:

        top_count = detect_top_count(question)

        target = (
            grouped["Amount"].min()
            if ascending
            else grouped["Amount"].max()
        )

        if top_count == 1:

            selected = grouped[
                grouped["Amount"] == target
            ]

        else:

            selected = grouped.head(top_count)

    metric_names = {
        "net": "Net revenue",
        "gross": "Gross revenue",
        "discount": "Discount",
        "quantity": "Quantity sold",
        "transactions": "Transactions"
    }

    for _, row in selected.iterrows():

        labels = []

        for dimension in dimensions:

            labels.append(
                dimension.title() + ": "
                + display_name(dimension, row[dimension])
            )

        print(" | ".join(labels))

        print(
            metric_names[metric] + ": "
            + (
                f"₹{row['Amount']:,.2f}"
                if metric != "quantity"
                and metric != "transactions"
                else f"{row['Amount']:,.0f}"
            )
        )

        print("-" * 40)

    return "Calculation completed successfully."


# ==========================================================
# 13. PRODUCT AND DATE COMBINED QUESTION
# ==========================================================

def answer_product_date(data, columns, metric, direction):

    product_col = columns["product"]
    date_col = columns["date"]

    if not product_col or not date_col:
        return "Product or date column is missing."

    value_col = columns[metric]

    if not value_col:
        return "Required calculation column is missing."

    product_totals = (
        data.groupby(product_col)[value_col]
        .sum()
        .reset_index()
    )

    product_totals.columns = ["Product", "Amount"]

    if product_totals.empty:
        return "No product records found."

    if direction == "lowest":
        target = product_totals["Amount"].min()
    else:
        target = product_totals["Amount"].max()

    selected_products = product_totals[
        product_totals["Amount"] == target
    ]

    print("\nPRODUCT AND DATE ANALYSIS")
    print("=" * 55)

    for _, row in selected_products.iterrows():

        product_name = row["Product"]

        print("\nProduct:", product_name)
        print("Total amount:", f"₹{row['Amount']:,.2f}")

        product_data = data[
            data[product_col] == product_name
        ]

        date_totals = (
            product_data.groupby(date_col)[value_col]
            .sum()
            .reset_index()
        )

        if direction == "lowest":
            date_target = date_totals[value_col].min()
        else:
            date_target = date_totals[value_col].max()

        best_dates = date_totals[
            date_totals[value_col] == date_target
        ]

        print("\nDate with the selected product's")
        print("highest/lowest daily amount:")

        for _, date_row in best_dates.iterrows():

            print(
                pd.Timestamp(date_row[date_col]).strftime(
                    "%d %B %Y"
                ),
                "| Amount:",
                f"₹{date_row[value_col]:,.2f}"
            )

    return "Product and date analysis completed."


# ==========================================================
# 14. MAIN QUESTION ANSWERING ENGINE
# ==========================================================

def answer_question(question, original_data):

    data, columns = prepare_data(original_data)

    dimensions = detect_dimensions(question)
    metric = detect_metric(question)
    direction = detect_direction(question)

    print("\n" + "=" * 55)
    print("BAKE BLISS BUSINESS ANSWER")
    print("=" * 55)

    print("Your question:", question)
    print("Detected dimensions:", dimensions)
    print("Detected metric:", metric)
    print("Ranking:", direction)

    # Apply basic filters
    data = apply_basic_filters(
        question,
        data,
        columns
    )

    if data.empty:
        return "No records match the requested filters."

    # Apply exact product/category/channel/payment filters
    data = apply_value_filters(
        question,
        data,
        columns,
        dimensions
    )

    if data.empty:
        return "No records match the requested values."

    # Check required metric
    if metric == "transactions":

        if not columns["order_id"]:
            return "Order ID column is missing."

    else:

        value_col = columns[metric]

        if not value_col:
            return "Required calculation column is missing."

    # Product + date question:
    # Find the selected product and its best/worst date.
    if (
        "product" in dimensions
        and "date" in dimensions
        and "on which day" in question.lower()
    ):

        return answer_product_date(
            data,
            columns,
            metric,
            direction
        )

    # Convert dimension names to actual Excel columns
    group_columns = []

    for dimension in dimensions:

        col = columns.get(dimension)

        if col and col not in group_columns:
            group_columns.append(col)

    if not group_columns:
        return "The requested analysis column is unavailable."

    # Transaction count
    if metric == "transactions":

        grouped = (
            data.groupby(group_columns)[columns["order_id"]]
            .nunique()
            .reset_index(name="Amount")
        )

    else:

        value_col = columns[metric]

        grouped = (
            data.groupby(group_columns)[value_col]
            .sum()
            .reset_index(name="Amount")
        )

    # Rename actual Excel columns to dimension names
    rename_map = {
        columns[dimension]: dimension
        for dimension in dimensions
        if columns.get(dimension)
    }

    grouped = grouped.rename(columns=rename_map)

    return display_results(
        grouped,
        dimensions,
        metric,
        direction,
        question
    )


# ==========================================================
# 15. QUESTION UNDERSTANDING TEST
# ==========================================================

def test_question_understanding():

    questions = [
        "Which product produces the highest revenue?",
        "Which product produces less revenue?",
        "Which product has the least sales?",
        "Which store earns more revenue?",
        "Which date had the highest sales?",
        "Which product sold the most units?",
        "Which payment method generates the highest revenue?",
        "Which channel produces the lowest revenue?",
        "Which category has the highest sales?",
        "Show top 5 products by revenue",
        "Compare sales by store",
        "Which product produced the highest revenue in December?"
    ]

    print("\nQUESTION UNDERSTANDING TEST")
    print("=" * 55)

    for question in questions:

        print("\nQuestion:", question)
        print("Dimensions:", detect_dimensions(question))
        print("Metric:", detect_metric(question))
        print("Direction:", detect_direction(question))


# ==========================================================
# 16. DATA CHANGE AND RESTORATION TEST
# ==========================================================

def test_change_and_restore(original_data):

    print("\nCHANGE AND RESTORATION TEST")
    print("=" * 55)

    data, columns = prepare_data(original_data)

    net_col = columns["net"]

    if not net_col:
        print("Net sales column missing.")
        return

    saved_data = deepcopy(data)

    original_total = saved_data[net_col].sum()

    changed_data = saved_data.copy()

    valid_rows = changed_data[net_col].dropna().index

    if len(valid_rows) == 0:
        print("No valid sales records.")
        return

    first_row = valid_rows[0]

    changed_data.loc[first_row, net_col] += 100

    changed_total = changed_data[net_col].sum()

    restored_data = saved_data.copy()

    restored_total = restored_data[net_col].sum()

    print("Original total:", f"₹{original_total:,.2f}")
    print("Temporary changed total:", f"₹{changed_total:,.2f}")
    print("Restored total:", f"₹{restored_total:,.2f}")

    if original_total == restored_total:
        print("\nSUCCESS: Data restored correctly.")
    else:
        print("\nERROR: Restoration failed.")


# ==========================================================
# 17. MAIN MENU
# ==========================================================

def main():

    try:
        data = load_data()

    except Exception as error:
        print("\nUnable to start:", error)
        return

    while True:

        print("\n")
        print("=" * 55)
        print("BAKE BLISS - BUSINESS QUESTION SYSTEM")
        print("=" * 55)

        print("1. Ask a business question")
        print("2. Test question understanding")
        print("3. Test data change and restoration")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            question = input(
                "\nAsk your business question: "
            ).strip()

            if question:

                try:
                    answer = answer_question(question, data)

                    print("\nANSWER:")
                    print(answer)

                except Exception as error:
                    print("\nUnable to answer this question:", error)

            else:
                print("Please enter a question.")

        elif choice == "2":

            test_question_understanding()

        elif choice == "3":

            test_change_and_restore(data)

        elif choice == "4":

            print("\nThank you for using Bake Bliss!")
            break

        else:

            print("Invalid choice. Select 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
