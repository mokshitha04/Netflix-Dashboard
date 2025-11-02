import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------
# Page Setup
# -----------------------
st.set_page_config(page_title="🎬 Movie Dashboard", layout="wide")
st.title("🎬 Netflix / Movie Dashboard")
st.markdown("Analyze movies dataset — view stats, trends, and visualizations easily.")

# -----------------------
# Load Dataset
# -----------------------
@st.cache_data
def load_data():
    df = pd.read_csv("mymoviedb.csv")
    df.columns = df.columns.str.strip()  # clean column names
    return df

df = load_data()

st.sidebar.header("🔍 Filters")

# -----------------------
# Detect Year Column
# -----------------------
possible_year_cols = [c for c in df.columns if "year" in c.lower()]
year_column = possible_year_cols[0] if possible_year_cols else None

# Convert year column to numeric if found
if year_column:
    df[year_column] = pd.to_numeric(df[year_column], errors="coerce")

# -----------------------
# Sidebar Filters
# -----------------------
genre_column = next((c for c in df.columns if "genre" in c.lower()), None)
country_column = next((c for c in df.columns if "country" in c.lower()), None)

selected_genre = st.sidebar.selectbox("Select Genre", 
    [None] + sorted(df[genre_column].dropna().unique().tolist()) if genre_column else [None])

selected_country = st.sidebar.selectbox("Select Country", 
    [None] + sorted(df[country_column].dropna().unique().tolist()) if country_column else [None])

selected_year = st.sidebar.selectbox("Select Year", 
    [None] + sorted(df[year_column].dropna().unique().tolist()) if year_column else [None])

# -----------------------
# Apply Filters
# -----------------------
filtered_df = df.copy()

if selected_genre and genre_column:
    filtered_df = filtered_df[filtered_df[genre_column] == selected_genre]

if selected_country and country_column:
    filtered_df = filtered_df[filtered_df[country_column] == selected_country]

if selected_year and year_column:
    filtered_df = filtered_df[filtered_df[year_column] == selected_year]

# -----------------------
# Summary Stats
# -----------------------
st.markdown("## 📈 Summary Statistics")
col1, col2, col3 = st.columns(3)

col1.metric("🎞️ Total Movies", len(filtered_df))
col2.metric("⭐ Avg Rating", 
             round(pd.to_numeric(filtered_df.get("Vote_Average", pd.Series(dtype=float)), errors="coerce").mean(), 2)
             if "Vote_Average" in filtered_df.columns else "N/A")
col3.metric("📅 Year Range", 
             f"{int(df[year_column].min())} - {int(df[year_column].max())}" if year_column else "N/A")

# -----------------------
# Genre Distribution
# -----------------------
st.markdown("## 🍿 Genre Distribution")
if genre_column:
    genre_count = filtered_df[genre_column].value_counts().reset_index()
    genre_count.columns = ['Genre', 'Count']

    fig1 = px.bar(genre_count, x='Genre', y='Count', color='Genre',
                  title="Movies by Genre", text='Count')
    st.plotly_chart(fig1, use_container_width=True)
else:
    st.warning("No 'Genre' column found in dataset.")

# -----------------------
# Movies Per Year
# -----------------------
st.markdown("## 📊 Movie Count per Year")
if year_column and df[year_column].notna().any():
    year_count = df[year_column].value_counts().sort_index().reset_index()
    year_count.columns = ['Year', 'Count']
    year_count = year_count.sort_values(by='Year')

    fig2 = px.line(
        year_count,
        x='Year',
        y='Count',
        title="Number of Movies Released Per Year",
        markers=True
    )
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.warning("No valid 'Year' data available to display movie counts.")

# -----------------------
# Country-wise Movie Distribution
# -----------------------
st.markdown("## 🌍 Country-wise Movie Count")
if country_column:
    country_count = filtered_df[country_column].value_counts().reset_index()
    country_count.columns = ['Country', 'Count']
    fig3 = px.bar(country_count, x='Country', y='Count', color='Country',
                  title="Movies by Country", text='Count')
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.warning("No 'Country' column found in dataset.")

# -----------------------
# Data Preview
# -----------------------
st.markdown("## 📋 Filtered Data Preview")
st.dataframe(filtered_df)

# -----------------------
# Download Button
# -----------------------
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button("⬇️ Download Filtered Data as CSV", data=csv, file_name="Filtered_Movies.csv", mime="text/csv")

st.markdown("---")
st.caption("Built with ❤️ using Streamlit, Pandas, and Plotly.")
