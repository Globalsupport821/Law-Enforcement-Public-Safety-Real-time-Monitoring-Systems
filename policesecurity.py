#!/usr/bin/env python
# coding: utf-8

# In[4]:


import mysql.connector as db
import pandas as pd
from datetime import datetime


# In[ ]:





# In[ ]:





# In[14]:


connection = db.connect(

                  host ="localhost",
                  user="root",
                  password="Root@123",
                  database="securech"
)
curr=connection.cursor()


# In[ ]:





# In[ ]:





# In[16]:


df=pd.read_csv("traffic_Stops.csv")


# In[ ]:





# In[17]:


df


# In[ ]:


##Remove the columns that only contains missing value


# In[7]:


df=df.dropna(axis=1,how='all',inplace=True)


# In[ ]:


##handle nan values


# In[18]:


df.isnull()


# In[19]:


df.isnull().mean()*100


# In[21]:


df["search_type"].unique()


# In[22]:


df["search_type"].fillna('unknown',inplace=True)


# In[23]:


df


# In[24]:


df["search_type"].unique()


# In[ ]:


#create table


# In[25]:


curr.execute("""create table traffic
(
id int auto_increment primary key,
stop_date datetime,
stop_time datetime,
country_name VARCHAR(20),
driver_gender VARCHAR(20),
driver_age_raw int,
driver_age INT,	
driver_race	VARCHAR(20),
violation_raw	VARCHAR(20),
violation VARCHAR(20),
search_conducted boolean,
search_type	VARCHAR(20),
stop_outcome VARCHAR(20),
is_arrested	VARCHAR(20),
stop_duration datetime,
drugs_related_stop boolean,
vehicle_number VARCHAR(20) 
)""")


# In[ ]:


##insert data into sql


# In[27]:


insert="""insert IGNORE into traffic(stop_date,stop_time,country_name,
driver_gender,driver_age_raw,driver_age,driver_race,violation_raw,violation,
search_conducted,search_type,stop_outcome,is_arrested,stop_duration,drugs_related_stop,vehicle_number
)
values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""
data = []
for _, row in df.iterrows():
    data .append(
        (     
    row['stop_date'],
    row['stop_time'],
    row['country_name'],
    row['driver_gender'],
    row['driver_age_raw'],
    row['driver_age'],
    row['driver_race'],
    row['violation_raw'],
    row['violation'],
    bool(row['search_conducted']),
    row['search_type']if pd.notnull(row['search_type']) else None,
    row['stop_outcome'],
    str(row['is_arrested']).upper(),
    row['stop_duration'],
    bool(row['drugs_related_stop']),
    row['vehicle_number']         
     
))

curr.executemany(insert,data)
connection.commit()

print(curr.rowcount,"rows inserted successfully.")

curr.close()
connection.close()


# In[ ]:





# In[ ]:




