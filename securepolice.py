#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import streamlit as st
import pandas as pd
import mysql.connector
import datetime as datetime



# In[ ]:

def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",      
            user="root",           # 🔹 your MySQL username
            password="Root@123",  # 🔹 your MySQL password
            database="securech"  
        )
        return connection
        cursor = conn.cursor()
    except mysql.connector.Error as e:
        st.error(f"Database connection error: {e}")
        return None
# ---------------------------


# In[ ]:


def fetchdata(query):
    connection = create_connection()
    if connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            result = cursor.fetchall()
            cols = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=cols)
        connection.close()
        return df
    return pd.DataFrame() 


# In[ ]:

data = pd.read_csv("traffic_stops.csv")

st.set_page_config(page_title="Secure Check Digital Ledger for Police Post Logs")

st.title("Digital Ledger for Police Post Logs")
st.header("police secure check logs view")
query = "SELECT * FROM traffic;" 
df = fetchdata(query)
df['stop_date'] = pd.to_datetime(df['stop_date']).dt.date
df['stop_time'] = pd.to_datetime(df['stop_time'], format='%H:%M:%S').dt.time
if not df.empty:
    filtered_df = df.copy()
    st.dataframe(df,use_container_width=True)
#####
st.header("Traffic Stop Prediction Form")

# ✅ Wrap everything inside st.form
with st.form("prediction_form"):

    # Stop details section
    st.subheader("Stop Details")
    stop_date = st.date_input("Stop Date")
    stop_time = st.time_input("Stop Time")
    country_name = st.text_input("Country Name")

    # Driver details section
    st.subheader("Driver Information")
    driver_gender = st.selectbox("Driver Gender", ["Male", "Female"])
    driver_age = st.number_input("Driver Age", min_value=20, max_value=100, value=30)
    driver_race = st.text_input("Driver Race")
    search_conducted = st.selectbox("Was a search conducted?", ["0", "1"])
    search_type = st.text_input("Search Type")

    # Violation section
    st.subheader("Violation")
    drugs_related_stop = st.selectbox("Was it drug related?", ["0", "1"])
    stop_duration = st.selectbox("Stop Duration", data['stop_duration'].dropna().unique())
    vehicle_number = st.text_input("Vehicle Number")
    timestamp = pd.Timestamp.now()

    # Submit button must be inside the form
    submitted = st.form_submit_button("Predict Stop Outcome & Violation")


if submitted:
    st.success("Form submitted successfully!")
    

# --- FORM END ---

if submitted:
    # Collect inputs into DataFrame
    input_data = pd.DataFrame({
        "stop_date": [stop_date],
        "stop_time": [stop_time],
        "country_name": [country_name],
        "driver_gender": [driver_gender],
        "driver_age": [driver_age],
        "driver_race": [driver_race],
        "search_conducted": [search_conducted],
        "search_type": [search_type],
        "drugs_related_stop": [drugs_related_stop],
        "stop_duration": [stop_duration],
        "vehicle_number": [vehicle_number],
        "timestamp": [timestamp]
    })

    st.write("🚓 Running prediction on the following input:")
    st.write(input_data)

    predict_outcome = "Warning"         # Example placeholder
    predict_violation = "Speeding"      # Example placeholder
    search_text = "Search not conducted"
    drug_text = "No drugs involved"

    st.markdown(f"""
            
            **prediction summary**
            -** predict violation:**{predict_violation}
            -** predict stop_outcome:**{predict_outcome}
            
            A{driver_age}-year-old {driver_gender} driver in{country_name} was stopped at {stop_time.strftime("%I:%M %p")} on {stop_date} and {search_text},
            and the stop{drug_text}.
            stop_duration:**{stop_duration}**.
            vehicle number:**{vehicle_number}**.
            """)
    ## create query search##
    
    st.title("Advanced Insights")

selected_query =[
    "What are the top 10 vehicle_Number involved in drug-related stops",
    "Which vehicles were most frequently searched",
    "Which driver age group had the highest arrest rate",
    "What is the gender distribution of drivers stopped in each country",
    "Which race and gender combination has the highest search rate",
    "What time of day sees the most traffic stops",
    "What is the average stop duration for different violations",
    "Are stops during the night more likely to lead to arrests",
    "Which violations are most associated with searches or arrests",
    "Which violations are most common among younger drivers (<25)",
    "Is there a violation that rarely results in search or arrest",
    "Which countries report the highest rate of drug-related stops",
    "What is the arrest rate by country and violation",
    "Which country has the most stops with search conducted",
    "Yearly Breakdown of Stops and Arrests by Country",
    "Driver Violation Trends Based on Age and Race",
    "Time Period Analysis of Stops, Number of Stops by Year,Month, Hour of the Day",
    "Violations with High Search and Arrest Rates",
    "Driver Demographics by Country (Age, Gender, and Race)",
    "Top 5 Violations with Highest Arrest Rates"
]
queries= {
    "What are the top 10 vehicle_Number involved in drug-related stops": 
"""
SELECT vehicle_number, COUNT(*) AS stop_count 
FROM traffic
GROUP BY vehicle_number 
ORDER BY stop_count DESC 
LIMIT 10;
""",

    "Which vehicles were most frequently searched": """
        SELECT vehicle_number, COUNT(*) AS search_count
        FROM traffic
        WHERE search_conducted = 1
        GROUP BY vehicle_number
        ORDER BY search_count DESC;
    """,

    "Which driver age group had the highest arrest rate": """
        SELECT driver_age,
               COUNT(CASE WHEN stop_outcome = "Arrest" THEN 1 END) * 100.0 / COUNT(*) AS is_arrested
        FROM traffic
        GROUP BY driver_age
        ORDER BY is_arrested DESC;
    """,

    "What is the gender distribution of drivers stopped in each country": """
        SELECT country_name,driver_gender, COUNT(*) AS stop_count
        FROM traffic
        GROUP BY country_name, driver_gender
        ORDER BY country_name, stop_count DESC;
    """,

    "Which race and gender combination has the highest search rate": """
        SELECT driver_race, driver_gender,
               COUNT(CASE WHEN search_conducted = 1 THEN 1 END) * 100.0 / COUNT(*) AS search_rate
        FROM traffic
        GROUP BY driver_race, driver_gender
        ORDER BY search_rate DESC;
    """,

    "What time of day sees the most traffic stops": """
   SELECT DATE_FORMAT(stop_time, '%H') AS hour, COUNT(*) AS stop_count
FROM traffic
GROUP BY hour
ORDER BY stop_count DESC;
""",
    
    "What is the average stop duration for different violations": """
        SELECT 
    violation_raw,
    AVG(
        CASE stop_duration
            WHEN '0-15 Min' THEN 7.5
            WHEN '15-30 Min' THEN 22.5
            WHEN '30-45 Min' THEN 37.5
            WHEN '45-60 Min' THEN 52.5
            WHEN '60+ Min' THEN 65  -- or some estimated average for open-ended bucket
            ELSE NULL               -- ignore unknowns
        END
    ) AS average_stop_duration_minutes
FROM 
    traffic
GROUP BY 
    violation_raw
ORDER BY 
    average_stop_duration_minutes DESC;

    """,

    "Are stops during the night more likely to lead to arrests": """
        SELECT CASE
           WHEN HOUR(stop_time) BETWEEN 20 AND 23 THEN 'Night'
           WHEN HOUR(stop_time) BETWEEN 0 AND 5 THEN 'Night'
           ELSE 'Day'
       END AS time_of_day,
       COUNT(CASE WHEN stop_outcome = 'Arrest' THEN 1 END) * 100.0 / COUNT(*) AS arrest_rate
FROM traffic
GROUP BY time_of_day;
    """,

    "Which violations are most associated with searches or arrests": """
        SELECT violation,
               COUNT(CASE WHEN search_conducted = 1 THEN 1 END) AS search_count,
               COUNT(CASE WHEN is_arrested = 1 THEN 1 END) AS arrest_count
        FROM traffic
        GROUP BY violation
        ORDER BY (search_count + arrest_count) DESC;
    """,

    "Which violations are most common among younger drivers (<25)": """
        SELECT violation, COUNT(*) AS stop_count
        FROM traffic
        WHERE driver_age < 25
        GROUP BY violation
        ORDER BY stop_count DESC;
    """,

    "Is there a violation that rarely results in search or arrest": """
        SELECT violation,
       COUNT(*) AS total_stops,
       AVG(CASE WHEN search_conducted = 1 OR is_arrested = 1 THEN 1.0 ELSE 0 END) AS action_rate
FROM traffic
GROUP BY violation
ORDER BY total_stops DESC;
    """,

    "Which countries report the highest rate of drug-related stops": """
        SELECT country_name,
       COUNT(*) AS total_stops,
       COUNT(CASE WHEN LOWER(violation) LIKE '%drug%' THEN 1 END) AS drug_stops
FROM traffic

GROUP BY country_name
ORDER BY drug_stops DESC;ORDER BY d DESC;
    """,

    "What is the arrest rate by country and violation": """
        SELECT country_name, violation_raw,
               COUNT(CASE WHEN is_arrested = 1 THEN 1 END) * 100.0 / COUNT(*) AS arrest_rate
        FROM traffic
        GROUP BY country_name, violation_raw
        ORDER BY arrest_rate DESC;
    """,

    "Which country has the most stops with search conducted": """
        SELECT country_name, COUNT(*) AS search_count
        FROM traffic
        WHERE search_conducted = 1
        GROUP BY country_name
        ORDER BY search_count DESC;
    """,

    "Yearly Breakdown of Stops and Arrests by Country": """
        SELECT country_name, YEAR(stop_time) AS year,
               COUNT(*) AS total_stops,
               COUNT(CASE WHEN is_arrested = 1 THEN 1 END) AS arrests
        FROM traffic
        GROUP BY country_name, year
        ORDER BY country_name, year;
    """,

    "Driver Violation Trends Based on Age and Race": """
        SELECT driver_age, driver_race, violation, COUNT(*) AS stop_count
        FROM traffic
        GROUP BY driver_age, driver_race, violation
        ORDER BY stop_count DESC;
    """,

    "Time Period Analysis of Stops, Number of Stops by Year,Month, Hour of the Day": """
       SELECT 
    YEAR(STR_TO_DATE(stop_date, '%Y-%m-%d')) AS year,
    MONTH(STR_TO_DATE(stop_date, '%Y-%m-%d')) AS month,
    CAST(SUBSTRING_INDEX(stop_time, ':', 1) AS UNSIGNED) AS hour,
    COUNT(*) AS stop_count
FROM traffic
WHERE 
    stop_date IS NOT NULL AND stop_time IS NOT NULL
GROUP BY year, month, hour
ORDER BY year, month, hour;
    """,

    "Violations with High Search and Arrest Rates": """
        SELECT violation,
       COUNT(CASE WHEN search_conducted = 1 THEN 1 END) * 100.0 / COUNT(*) AS search_rate,
       COUNT(CASE WHEN is_arrested = 'TRUE' THEN 1 END) * 100.0 / COUNT(*) AS arrest_rate
FROM traffic
GROUP BY violation
ORDER BY (search_rate + arrest_rate) DESC;

    """,

    "Driver Demographics by Country (Age, Gender, and Race)": """
        SELECT country_name, driver_age, driver_gender, driver_race, COUNT(*) AS stop_count
        FROM traffic
        GROUP BY country_name, driver_age, driver_gender, driver_race
        ORDER BY country_name, stop_count DESC;
    """,
    "Top 5 Violations with Highest Arrest Rates": """
SELECT violation, 
       COUNT(*) AS total, 
       SUM(CASE WHEN is_arrested = 'TRUE' THEN 1 ELSE 0 END) AS arrests,
       SUM(CASE WHEN is_arrested = 'TRUE' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS arrest_rate
FROM traffic
GROUP BY violation
ORDER BY arrest_rate DESC
LIMIT 5;
"""
}

selected_query = st.selectbox("Select a query to run:", list(queries.keys()), key="query_selectbox")

# MySQL connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Root@123",
    database="securech"
)
cursor = connection.cursor()
# Run selected query
if st.button("Run Query"):
    query = queries[selected_query]
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        df = pd.DataFrame(rows, columns=[desc[0] for desc in cursor.description])
        if df.empty:
            st.warning("Query executed successfully but returned no data.")
        else:
            st.dataframe(df)
    except Exception as e:
        st.error(f"Error executing query: {e}")


