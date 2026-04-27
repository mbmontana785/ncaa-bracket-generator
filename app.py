import numpy as np
import pandas as pd
import streamlit as st

############## CHANGE SIMULATE GAME FUNCTION TO WORK WITH MATCHUP ID STRING ####################

rng = None

#Region order
#The Final Four will be the winners of the first and second regions in one game and the third and fourth in the other
#This is the men's regions followed by the women's regions

region_order = ['East', 'South', 'Midwest', 'West', 'Fort Worth 1', 'Sacramento 4', 'Sacramento 2', 'Fort Worth 3']

#The order that the seeds are arranged in a bracket
#This idea is for winners to remain on consecutive rows in later rounds

seed_bracket_order = [1, 16, 8, 9, 5, 12, 4, 13, 6, 11, 3, 14, 7, 10, 2, 15]

def get_matchup_rows(df_teams, df_preds):
    """
    Build matchup ID strings like '2026_1275_1374' from pairs of rows.

    Assumes:
    - all rows in df have the same Season
    - TeamID values should be paired as rows 0-1, 2-3, 4-5, etc.
    """
    season = str(df_teams['Season'].mode()[0])

    matchup_ids = []

    for i in range(0, len(df_teams), 2):
        team1 = str(df_teams.iloc[i]['TeamID'])
        team2 = str(df_teams.iloc[i + 1]['TeamID'])
        matchup_ids.append(f"{season}_{team1}_{team2}")

    df_preds = df_preds[df_preds['ID'].isin(matchup_ids)]

    return df_preds

#Game simulation function
#Simple for now. This is the first in what will be several layers of functions

def simulate_games(preds, rng=rng):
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
    
    losers = []

    for idx, row in preds.iterrows():
        draw = rng.random()
        if draw < row['Pred']:
            losers.append(int(row['ID'][10:14]))
        else:
            losers.append(int(row['ID'][5:9]))  
    
    return losers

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

    #Before tournament simulation, order the tourney_teams dataframe
    tourney_teams['Region'] = pd.Categorical(tourney_teams['Region'], categories = region_order, ordered = True)
    tourney_teams['Seed'] = pd.Categorical(tourney_teams['Seed'], categories = seed_bracket_order, ordered = True)

    tourney_teams = tourney_teams.sort_values(by = ['Region', 'Seed', 'TeamID']).reset_index(drop = True)

    #Filtering for same seeds in any region to create play-in games
    seed_counts = (
    tourney_teams
    .groupby(['Region', 'Seed'])
    .size()
    .reset_index(name='Count')
)

    play_in_seeds = seed_counts[seed_counts['Count'] > 1]
    play_in_seeds = play_in_seeds.drop(columns = ['Count'])

    play_in_teams = pd.merge(tourney_teams, play_in_seeds, on = ['Region', 'Seed'], how = 'right')

    st.write("Play-in teams")
    st.write(play_in_teams)

    matchup_rows = get_matchup_rows(play_in_teams, subs)

    st.write("Tournament teams")
    st.write(tourney_teams)

    st.write("Matchup Rows")
    st.write(matchup_rows)

    losers = simulate_games(matchup_rows)

    st.write(f"Losers: {losers}")

    tourney_teams = tourney_teams[~tourney_teams['TeamID'].isin(losers)]

    # st.write("Losers")
    # st.write(losers)

    # play_in_losers = play_in_teams[play_in_teams['TeamID'].isin(winners)]

    st.write(f"Tournament teams after elimination of play-in losers")
    st.write(tourney_teams)

    matchup_rows = get_matchup_rows(tourney_teams, subs)







    # #We should probably start tournament simulation with the play-in games. 
    # #Let's start by finding the duplicate seeds by Region
    # seed_counts = tourney_teams.groupby(['Region', 'Seed']).size().reset_index(name = 'Count')
    # seed_counts = seed_counts[seed_counts['Count'] > 1][['Region', 'Seed']]

    # #Ordering by region and seed so we get play-in opponents on adjacent rows
    # play_in = pd.merge(seed_counts, tourney_teams, on = ['Region', 'Seed'], how = 'left').sort_values(by = ['Region', 'Seed', 'TeamID'])
   
    
    # #Adding an Opp1 column by reversing every pair of values in the TeamName column
    # play_in['Opp1'] = (
    # play_in.groupby(['Region', 'Seed'])['TeamName']
    # .transform(lambda s: s.iloc[::-1].values)
# )

    

    # winners = []

    # for row in matchup_rows:
    #     winners.append(simulate_game(row['Pred']))



    # #Now we need matchup_ids so we can filter from the Submissions csv
    # matchup_ids = []

    # for i in range(0, len(play_in), 2):
    #     season = str(play_in.iloc[i]['Season'])
    #     team1 = str(play_in.iloc[i]['TeamID'])
    #     team2 = str(play_in.iloc[i + 1]['TeamID'])
    #     matchup_ids.append(f"{season}_{team1}_{team2}")

    # probs = subs[subs['ID'].isin(matchup_ids)]
    # st.write(probs)

    # #We can see for now that Miami OH (ID 1275) is playing SMU (ID 1374)
    # #The Pred column in probs is the probability of the team with the lower ID number winning
    # #So for example .4982 is the probability that Miami OH wins

    # #We call the function and input that probability. For now we want a truly random generation
    # #So we don't provide an rng paramater

    # #We'll create a button that will call the function
    # ####### If the gender variable wasn't stored in session_state, click
    # ####### the whole script would rerun and we'd lose the gender value
    # ####### And we'd be back at the point where we choose men's or women's tournament

    # #Now using the gender variable to decide which sample game will be predicted

    # if st.session_state.gender == "Men":

    #     st.write("This button predicts Miami OH vs. SMU")

    #     if st.button('Predict Miami OH vs. SMU'):
    #         result = simulate_game(.4892)
    #         if result == 'lower':
    #             st.write('Miami OH wins!')
    #         else:
    #             st.write('SMU wins!')
    
    # else:
    #     st.write("This button predicts Nebraska vs. Richmond")

    #     if st.button('Predict Nebraska vs. Richmond'):
    #         result = simulate_game(.4703)
    #         if result == 'lower':
    #             st.write('Nebraska wins!')
    #         else:
    #             st.write('Richmond wins!')