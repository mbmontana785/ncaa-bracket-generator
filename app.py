import numpy as np
import pandas as pd
import streamlit as st

#Setting wide layout so title can fit on one line
st.set_page_config(layout="wide")

#Title
st.title("NCAA Tournament Bracket Generator")

#Instructions
gender = st.radio(
    "Select your tournament",
    ["Men", "Women"],
index=None
)

if gender is not None:
    st.write(f"You have selected the {gender.lower()}'s tournament")

