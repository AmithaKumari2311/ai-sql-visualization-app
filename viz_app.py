import streamlit as st
import pandas as pd
import plotly.express as px
from db_utils import create_database
from agent import get_llm, generate_sql
from sqlalchemy import text

st.title("📊 Visualization App")

file = st.file_uploader("Upload CSV", type=["csv"])

if file:
    engine, df = create_database(file)

    st.dataframe(df.head())

    llm = get_llm()

    question = st.text_input("Ask question")

    if question:
        sql = generate_sql(llm, question, list(df.columns))

        try:
            with engine.connect() as conn:
                result = conn.execute(text(sql))
                rows = result.fetchall()
                cols = result.keys()

            result_df = pd.DataFrame(rows, columns=cols)

            st.subheader("📊 Answer")
            st.dataframe(result_df)

            # ---------------- VISUALIZATION ---------------- #
            if result_df.shape[1] >= 2:

                col1 = result_df.columns[0]
                col2 = result_df.columns[1]

                # Convert numeric
                result_df[col2] = pd.to_numeric(result_df[col2], errors="coerce")
                result_df = result_df.dropna(subset=[col2])

                # Try time series
                parsed_dates = pd.to_datetime(result_df[col1], errors="coerce")

                if parsed_dates.notna().sum() > 0:
                    result_df["date"] = parsed_dates
                    result_df = result_df.dropna(subset=["date"])

                    if result_df[col2].nunique() > 1:
                        fig = px.line(
                            result_df.sort_values("date"),
                            x="date",
                            y=col2,
                            markers=True,
                            title="📈 Trend"
                        )
                        st.plotly_chart(fig)
                    else:
                        st.warning("Data constant — no line chart")

                else:
                    fig = px.bar(result_df, x=col1, y=col2)
                    st.plotly_chart(fig)

        except Exception as e:
            st.error(e)