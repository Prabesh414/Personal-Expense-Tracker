# streamlit run app.py
import streamlit as st
import pandas as pd

# ================= Load or create CSV =================
try:
    df = pd.read_csv("expenses.csv")
except FileNotFoundError:
    df = pd.DataFrame(columns=["Date", "Category", "Amount", "Notes"])

# ================= Ensure correct data types =================
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Date"] = df["Date"].fillna(pd.Timestamp.today())  # fill missing dates
df["Category"] = df["Category"].astype(str)
df["Notes"] = df["Notes"].astype(str)

# ================= Add Expense =================
st.header("Add Expense")
date = st.date_input("Date", key="add_date")
category = st.selectbox("Category", ["Food", "Transport", "Bills", "Other"], key="add_category")
amount = st.number_input("Amount", min_value=0.0, value=0.0, key="add_amount")
notes = st.text_input("Notes", key="add_notes")

if st.button("Add Expense", key="add_btn"):
    new_row = {
        "Date": pd.to_datetime(date).strftime('%Y-%m-%d'),
        "Category": str(category),
        "Amount": float(amount),
        "Notes": str(notes)
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv("expenses.csv", index=False)
    st.success("Expense added!")

# ================= Display Expenses =================
st.header("All Expenses")
df_display = df.copy()
df_display.insert(0, "S.No", range(1, len(df_display)+1))
st.dataframe(df_display)

# ================= Edit / Remove Expense =================
st.header("Edit / Remove Expense")
if not df.empty:
    display_indices = [i+1 for i in df.index]  # 1-based indices for display
    selected_display_index = st.selectbox("Select expense to edit/remove", display_indices, key="select_expense_index")
    selected_index = selected_display_index - 1  # map back to actual DataFrame index
    selected_row = df.loc[selected_index]

    edit_date = st.date_input("Date", selected_row["Date"], key="edit_date")
    edit_category = st.selectbox(
        "Category",
        ["Food", "Transport", "Bills", "Other"],
        index=["Food", "Transport", "Bills", "Other"].index(selected_row["Category"]),
        key="edit_category"
    )
    edit_amount = st.number_input("Amount", min_value=0.0, value=float(selected_row["Amount"]), key="edit_amount")
    edit_notes = st.text_input("Notes", selected_row["Notes"], key="edit_notes")

    if st.button("Update Expense", key="update_btn"):
        df.loc[selected_index] = [pd.to_datetime(edit_date), str(edit_category), float(edit_amount), str(edit_notes)]
        df.to_csv("expenses.csv", index=False)
        st.success("Expense updated!")

    if st.button("Remove Expense", key="remove_btn"):
        df = df.drop(selected_index).reset_index(drop=True)
        df.to_csv("expenses.csv", index=False)
        st.success("Expense removed!")

# ================= Charts =================
st.header("Expenses by Category")
if not df.empty:
    summary = df.groupby("Category")["Amount"].sum()
    st.bar_chart(summary)

st.header("Monthly Expenses")
if not df.empty:
    monthly_summary = df.groupby(df['Date'].dt.to_period('M'))['Amount'].sum()
    monthly_summary.index = monthly_summary.index.to_timestamp()
    st.line_chart(monthly_summary)
