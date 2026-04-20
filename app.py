import numpy as np
import pandas as pd
import streamlit as st

#Setting wide layout so title can fit on one line
st.set_page_config(layout="wide")

#Title
st.title("March Madness Bracket Generator")

#Header
st.header(":basketball: NCAA Tournament Predictions :basketball:")

#Button instructions
st.write("Select your tournament")

# Default value
gender = None

#Columns for each button
col1, col2 = st.columns(2)

#Instructions
with col1:
    if st.button("Men"):
        gender = "Men"

with col2:
    if st.button("Women"):
        gender = "Women"
    
if gender is not None:
    st.write(f"You have selected the {gender.lower()}'s tournament")

