import pandas as pd


def extract_excel_text(uploaded_file):
    """
    Reads all sheets from an Excel file
    and converts them into readable text.
    """
    excel_data = pd.read_excel(uploaded_file, sheet_name=None)
    pages = []

    page_num = 1
    for sheet_name, df in excel_data.items():
        text = f"Sheet: {sheet_name}\n"
        text += df.fillna("").to_string(index=False)

        pages.append({
            "page": page_num,
            "text": text
        })
        page_num += 1

    return pages
