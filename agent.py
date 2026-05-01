from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

def get_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model="llama-3.3-70b-versatile"
    )

def generate_sql(llm, question, columns):
    prompt = f"""
You are an expert SQL analyst.

Database: SQLite
Table: data
Columns: {columns}

Rules:
- Only SQL
- No explanation
- No markdown
- Use SQLite syntax
- DO NOT use EXTRACT()
- For time series use:
  strftime('%Y-%m', column)
- Use correct column names

Question: {question}
"""
    response = llm.invoke(prompt)
    return response.content.strip().replace("```sql", "").replace("```", "")