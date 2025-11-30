
# -*- coding: utf-8 -*-
"""
Diwali Sales Analysis Web App (Flask + Plotly)
Run with: python app.py
"""
import os
import pandas as pd
from flask import Flask, render_template
import plotly.express as px

APP_TITLE = "Diwali Sales Analysis"
CSV_PATH = os.getenv("DIWALI_CSV", "Diwali_Sales_Data.csv")  # set env var DIWALI_CSV if needed

app = Flask(__name__)

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["Orders"] = pd.to_numeric(df.get("Orders"), errors="coerce")
    df["Amount"] = pd.to_numeric(df.get("Amount"), errors="coerce")
    df = df.dropna(subset=["Amount", "Orders"]).copy()
    return df

def compute_kpis(df: pd.DataFrame):
    total_sales = float(df["Amount"].sum())
    total_orders = int(df["Orders"].sum())
    aov = (total_sales / total_orders) if total_orders else 0.0
    unique_customers = df["User_ID"].nunique() if "User_ID" in df.columns else None
    unique_states = df["State"].nunique() if "State" in df.columns else None
    return {
        "total_sales": total_sales,
        "total_orders": total_orders,
        "aov": aov,
        "unique_customers": unique_customers,
        "unique_states": unique_states,
    }

def build_figures(df: pd.DataFrame):
    figs = {}
    if "Product_Category" in df.columns:
        cat_sales = (df.groupby("Product_Category")["Amount"]
                       .sum().sort_values(ascending=False)
                       .head(10).reset_index())
        figs["cat"] = px.bar(cat_sales, x="Product_Category", y="Amount",
                             title="Top Product Categories by Sales",
                             text_auto=True, color="Amount",
                             color_continuous_scale="Viridis")
    if "State" in df.columns:
        state_sales = (df.groupby("State")["Amount"]
                         .sum().sort_values(ascending=False)
                         .head(10).reset_index())
        figs["state"] = px.bar(state_sales, x="State", y="Amount",
                               title="Top States by Sales",
                               text_auto=True, color="Amount",
                               color_continuous_scale="Plasma")
    if "Zone" in df.columns:
        zone_sales = df.groupby("Zone")["Amount"].sum().reset_index()
        figs["zone"] = px.pie(zone_sales, names="Zone", values="Amount",
                              title="Sales Share by Zone", hole=0.45)
    if "Gender" in df.columns:
        gender_sales = df.groupby("Gender")["Amount"].sum().reset_index()
        figs["gender"] = px.pie(gender_sales, names="Gender", values="Amount",
                                title="Sales Share by Gender")
    if "Age_Group" in df.columns:
        age_sales = df.groupby("Age_Group")["Amount"].sum().reset_index()
        figs["age"] = px.bar(age_sales, x="Age_Group", y="Amount",
                             title="Sales by Age Group",
                             text_auto=True, color="Amount",
                             color_continuous_scale="Cividis")
    for fig in figs.values():
        fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return figs

@app.route("/")
def index():
    if not os.path.exists(CSV_PATH):
        return render_template("missing.html", csv_path=CSV_PATH, app_title=APP_TITLE)
    df = load_data(CSV_PATH)
    kpis = compute_kpis(df)
    figs = build_figures(df)
    fig_html = {name: fig.to_html(include_plotlyjs="cdn", full_html=False) for name, fig in figs.items()}
    table_df = df[["User_ID", "Cust_name", "State", "Zone", "Occupation",
                   "Product_Category", "Orders", "Amount"]].head(50)
    return render_template(
        "index.html",
        app_title=APP_TITLE,
        kpis=kpis,
        fig_html=fig_html,
        table=table_df.to_dict(orient="records"),
        columns=list(table_df.columns),
        csv_path=CSV_PATH,
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)

