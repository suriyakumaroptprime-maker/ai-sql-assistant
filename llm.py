import os
from groq import Groq
from prompts import SYSTEM_PROMPT, FIX_PROMPT, EXPLAIN_PROMPT

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_sql(user_input, history, tables):
    messages = [{"role":"system","content":SYSTEM_PROMPT + str(tables)}]
    messages += history
    messages.append({"role":"user","content":user_input})

    res = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=messages
    )
    return res.choices[0].message.content

def fix_sql(sql, error):
    res = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {"role":"system","content":FIX_PROMPT},
            {"role":"user","content":f"SQL:{sql}\nError:{error}"}
        ]
    )
    return res.choices[0].message.content

def explain_sql(sql):
    res = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {"role":"system","content":EXPLAIN_PROMPT},
            {"role":"user","content":sql}
        ]
    )
    return res.choices[0].message.content
