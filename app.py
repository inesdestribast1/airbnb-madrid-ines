import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Airbnb Inés", layout="wide")

st.title("Inés Destribats") 


@st.cache_data
def load_data():
    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "airbnb.csv")
    try:
     
        df = pd.read_csv(file_path, sep=None, engine='python', on_bad_lines='skip')
        df.columns = df.columns.str.replace('"', '').str.replace("'", "").str.strip()
        
       
        if 'neighbourhood_group' in df.columns:
            df = df.dropna(subset=['neighbourhood_group'])
        if 'room_type' in df.columns:
            df = df.dropna(subset=['room_type'])
            
   
        if 'price' in df.columns:
            df['price'] = pd.to_numeric(df['price'].astype(str).str.replace('"', ''), errors='coerce').fillna(0)
        if 'number_of_reviews' in df.columns:
            df['number_of_reviews'] = pd.to_numeric(df['number_of_reviews'], errors='coerce').fillna(0)
            
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

df = load_data()

if df is not None:
    
    st.sidebar.header("Dashboard Filters")
    
    
    districts = sorted([str(x) for x in df['neighbourhood_group'].unique() if pd.notna(x)])
    selected_districts = st.sidebar.multiselect("Select Neighborhoods", options=districts, default=districts[:3])

    
    room_types = sorted([str(x) for x in df['room_type'].unique() if pd.notna(x)])
    selected_rooms = st.sidebar.multiselect("Room Type", options=room_types, default=room_types)

   
    df_f = df[(df['neighbourhood_group'].isin(selected_districts)) & (df['room_type'].isin(selected_rooms))]

   
    c1, c2, c3 = st.columns(3)
    if not df_f.empty:
        c1.metric("Total Listings", len(df_f))
        c2.metric("Avg Price", f"{df_f['price'].mean():.2f} €")
        c3.metric("Avg Reviews", f"{df_f['number_of_reviews'].mean():.1f}")

    st.divider()

   
    tab1, tab2 = st.tabs(["📊 Market Analysis", "🔮 Price Predictor"])

    with tab1:
        if not df_f.empty:
            col_a, col_b = st.columns(2)
            with col_a:
                fig1 = px.pie(df_f, names='room_type', title="Distribution by Room Type", hole=0.4)
                st.plotly_chart(fig1, use_container_width=True)
            with col_b:
                fig2 = px.box(df_f, x='room_type', y='price', color='room_type', title="Price Distribution")
                st.plotly_chart(fig2, use_container_width=True)
            
            st.subheader("Correlation: Reviews vs Price")
            fig3 = px.scatter(df_f, x='number_of_reviews', y='price', color='room_type', hover_name='name')
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("Please select at least one neighborhood.")

    with tab2:
        st.subheader("Price Recommendation Simulator")
        z = st.selectbox("Neighborhood", districts)
        t = st.selectbox("Type", room_types)
        res = df[(df['neighbourhood_group'] == z) & (df['room_type'] == t)]
        if not res.empty:
            st.success(f"### Suggested price: {res['price'].mean():.2f} € / night")
        else:
            st.warning("No data for this combination.")
else:
    st.error("Make sure 'airbnb.csv' is in the same folder as 'app.py'")

