
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Modern Sales Dashboard", layout="wide")
st.title("📊 Sales Performance Dashboard")

st.markdown("""
Track revenue, profit and sales performance across regions,
categories and products in real time.
""")

st.markdown("""
<style>
.stApp {background:#0f172a;color:white;}
.kpi{background:linear-gradient(135deg,#6d28d9,#06b6d4);padding:18px;border-radius:18px;
box-shadow:0 0 20px rgba(6,182,212,.3);text-align:center;color:white;}
h1,h2,h3{color:#e2e8f0;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def sample():
    np.random.seed(42)
    months=pd.date_range("2025-01-01",periods=12,freq="MS")
    regions=["North","South","East","West"]
    cats=["Electronics","Furniture","Office"]
    prods=["Laptop","Chair","Desk","Phone","Printer","Monitor"]
    rows=[]
    for m in months:
        for _ in range(40):
            rev=np.random.randint(1000,12000)
            prof=rev*np.random.uniform(.08,.3)
            rows.append([m, np.random.choice(regions), np.random.choice(cats),
                         np.random.choice(prods), rev, prof,
                         np.random.choice(["Positive","Neutral","Negative"],p=[.6,.25,.15]),
                         np.random.randint(3,6)])
    return pd.DataFrame(rows,columns=["Month","Region","Category","Product","Revenue","Profit","Sentiment","Rating"])

uploaded=st.file_uploader("📥 Upload CSV",type="csv")
df=pd.read_csv(uploaded,parse_dates=["Month"]) if uploaded else sample()

st.sidebar.header("Filters")
regions=st.sidebar.multiselect("Region",df.Region.unique(),default=list(df.Region.unique()))
cats=st.sidebar.multiselect("Category",df.Category.unique(),default=list(df.Category.unique()))
search=st.sidebar.text_input("Search product")
f=df[df.Region.isin(regions)&df.Category.isin(cats)]
if search:
    f=f[f.Product.str.contains(search,case=False)]

rev=f.Revenue.sum()
prof=f.Profit.sum()
rating=f.Rating.mean()

c1,c2,c3=st.columns(3)
for c,title,val in [(c1,"Revenue",f"₹{rev:,.0f}"),(c2,"Profit",f"₹{prof:,.0f}"),(c3,"Avg Rating",f"{rating:.1f} ⭐")]:
    with c:
        st.markdown(f"<div class='kpi'><h3>{title}</h3><h2>{val}</h2></div>",unsafe_allow_html=True)

col1,col2=st.columns(2)
with col1:
    fig=px.bar(f.groupby("Region",as_index=False).Revenue.sum(),x="Region",y="Revenue",
               color="Revenue",color_continuous_scale="Tealgrn")
    st.plotly_chart(fig,use_container_width=True)
with col2:
    fig=px.pie(f,names="Category",values="Revenue",hole=.5,color_discrete_sequence=px.colors.qualitative.Bold)
    st.plotly_chart(fig,use_container_width=True)

col3,col4=st.columns(2)
with col3:
    m=f.groupby("Month",as_index=False).Revenue.sum()
    fig=px.line(m,x="Month",y="Revenue",markers=True)
    st.plotly_chart(fig,use_container_width=True)
with col4:
    top=f.groupby("Product",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False).head(8)
    fig=px.bar(top,x="Revenue",y="Product",orientation="h",color="Revenue",color_continuous_scale="Viridis")
    st.plotly_chart(fig,use_container_width=True)

col5,col6=st.columns(2)
with col5:
    fig=go.Figure(go.Indicator(mode="gauge+number",value=rating,domain={'x':[0,1],'y':[0,1]},
        gauge={'axis':{'range':[0,5]},'bar':{'color':'cyan'}}))
    st.plotly_chart(fig,use_container_width=True)
with col6:
    fig=px.pie(f,names="Sentiment",hole=.6)
    st.plotly_chart(fig,use_container_width=True)

st.dataframe(f.head(20),use_container_width=True)
