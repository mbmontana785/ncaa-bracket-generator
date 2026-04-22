import numpy as np
import pandas as pd
import streamlit as st

#Game simulation function
#Simple for now. This is the first in what will be several layers of functions

def simulate_game(prob_lower_id_wins, rng=None):
    """
    Simulate one game.

    Parameters
    ----------
    prob_lower_id_wins : float
        Probability that the lower-ID team wins.
    rng : numpy.random.Generator or None, default None
        Random number generator. If None, a fresh generator is created.

    Returns
    -------
    str
        'lower' if lower-ID team wins, otherwise 'higher'.
    """
    if rng is None:
        rng = np.random.default_rng()

    draw = rng.random()
    return "lower" if draw < prob_lower_id_wins else "higher"

#Setting wide layout so title can fit on one line
st.set_page_config(layout="wide")

#Bringing in dataframes
subs = pd.read_csv('data/Submission_5.csv')
tourney_teams = pd.read_csv('data/tournament26.csv')
tourney_results = pd.read_csv('data/2026_NCAA_Results.csv')


############## Session state #####################
#Highlighting this because it can make Streamlit very tricky
#We are initializing a gender variable and storing it in session_state
#Later in the app we select Men's or Women's Tournament. 
#That creates a gender variable and that value has to persist later when we press other buttons (like for preditions)
#So here gender is established as None if it's not stored in session_state

if "gender" not in st.session_state:
    st.session_state.gender = None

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

########### This is where we store "Men" or "Women" in session_state
with col1:
    if st.button("Men"):
        st.session_state.gender = "Men"

with col2:
    if st.button("Women"):
        st.session_state.gender = "Women"

# Pull current value from session state
gender = st.session_state.gender
    
if gender is not None:
    st.write(f"You have selected the {gender.lower()}'s tournament")
    gender_code = gender[0].upper()

    #Filter dataframes by gender (can only do with with tournament teams and results)
    tourney_teams = tourney_teams[tourney_teams['Gender'] == gender_code]
    tourney_results = tourney_results[tourney_results['Gender'] == gender_code]
    
    #Starting tourney prediction df with first column, just the team names
    tourney_preds = tourney_results[['TeamName']]

    #We should probably start tournament simulation with the play-in games. 
    #Let's start by finding the duplicate seeds by Region
    seed_counts = tourney_teams.groupby(['Region', 'Seed']).size().reset_index(name = 'Count')
    seed_counts = seed_counts[seed_counts['Count'] > 1][['Region', 'Seed']]

    #Ordering by region and seed so we get play-in opponents on adjacent rows
    play_in = pd.merge(seed_counts, tourney_teams, on = ['Region', 'Seed'], how = 'left').sort_values(by = ['Region', 'Seed', 'TeamID'])
   
    
    #Adding an Opp1 column by reversing every pair of values in the TeamName column
    play_in['Opp1'] = (
    play_in.groupby(['Region', 'Seed'])['TeamName']
    .transform(lambda s: s.iloc[::-1].values)
)

    st.write(play_in)


    #Now we need matchup_ids so we can filter from the Submissions csv
    matchup_ids = []

    for i in range(0, len(play_in), 2):
        season = str(play_in.iloc[i]['Season'])
        team1 = str(play_in.iloc[i]['TeamID'])
        team2 = str(play_in.iloc[i + 1]['TeamID'])
        matchup_ids.append(f"{season}_{team1}_{team2}")

    probs = subs[subs['ID'].isin(matchup_ids)]
    st.write(probs)

    #We can see for now that Miami OH (ID 1275) is playing SMU (ID 1374)
    #The Pred column in probs is the probability of the team with the lower ID number winning
    #So for example .4982 is the probability that Miami OH wins

    #We call the function and input that probability. For now we want a truly random generation
    #So we don't provide an rng paramater

    #We'll create a button that will call the function
    ####### If the gender variable wasn't stored in session_state, click
    ####### the whole script would rerun and we'd lose the gender value
    ####### And we'd be back at the point where we choose men's or women's tournament

    #Now using the gender variable to decide which sample game will be predicted

    if st.session_state.gender == "Men":

        st.write("This button predicts Miami OH vs. SMU")

        if st.button('Predict Miami OH vs. SMU'):
            result = simulate_game(.4892)
            if result == 'lower':
                st.write('Miami OH wins!')
            else:
                st.write('SMU wins!')
    
    else:
        st.write("This button predicts Nebraska vs. Richmond")

        if st.button('Predict Nebraska vs. Richmond'):
            result = simulate_game(.4703)
            if result == 'lower':
                st.write('Nebraska wins!')
            else:
                st.write('Richmond wins!')