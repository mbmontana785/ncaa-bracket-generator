import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype
import streamlit as st

rng = None #random seed generator for the game_simulation function

### Region order ###

#The Final Four will be the winners of the first and second regions in one game and the third and fourth in the other
#This is the men's regions followed by the women's regions (nomenclature is a little different for women)

region_order = ['East', 'South', 'Midwest', 'West', 'Fort Worth 1', 'Sacramento 4', 'Sacramento 2', 'Fort Worth 3']

### Seed order ###

#The order that the seeds are arranged in a bracket
#The idea is for winners to remain on consecutive rows in later rounds

seed_bracket_order = [1, 16, 8, 9, 5, 12, 4, 13, 6, 11, 3, 14, 7, 10, 2, 15]

### Functions ###
def get_matchup_rows(df_teams, df_preds):
    """
    Build matchup ID strings like '2026_1275_1374' from pairs of rows.

    Assumes:
    - all rows in df have the same Season
    - TeamID values should be paired as rows 0-1, 2-3, 4-5, etc.

    Args: Takes the tournament dataframe and the submission file that contains probs for every combination of teams

    Returns: Submission dataframe (matchup_id and prob) filtered for games we're predicting
    """
    season = str(df_teams['Season'].mode()[0])

    matchup_ids = []

    for i in range(0, len(df_teams), 2):
        team1 = str(df_teams.iloc[i]['TeamID'])
        team2 = str(df_teams.iloc[i + 1]['TeamID'])
        low, high = sorted([team1, team2])
        matchup_ids.append(f"{season}_{low}_{high}")

    df_preds = df_preds[df_preds['ID'].isin(matchup_ids)]

    return df_preds

#Game simulation function
def simulate_games(preds, rng=None):
    #This creates a random number generator object
    if rng is None:
        rng = np.random.default_rng()

    winners = []
    losers = []

    #Run three trials. Winner is best of three
    for _, row in preds.iterrows():
        # rng.random() produces a float between 0 and 1. If it's less than Pred, Team 1 wins. Otherwise, Team 2 wins
        # This line runs the three trials with a different rng.random() each time
        wins = sum(rng.random() < row['Pred'] for _ in range(3))

        # If the sum of wins is 2 or more, Team 1 is the winner. Otherwise, Team 2 is the winner
        if wins >= 2:
            winners.append(int(row['ID'][5:9]))
            losers.append(int(row['ID'][10:14]))
        else:
            winners.append(int(row['ID'][10:14]))
            losers.append(int(row['ID'][5:9]))

    return winners, losers

# This function actually does more than we need it to do right now.
# For now, we just need to know that it basically creates the dictionary that we use to display game predictions
def update_tourney_preds(win_list, lose_list, team_df, pred_df, team_dict, round_name):
    """
    Workhorse function that takes lists of winners and losers, 
    the dataframe of teams remaining in the tournament,
    the prediction dataframe, and the name of the round
    Outputs the updated prediction dataframe and a dict of predicted results

    """
    
    df = team_df.copy()
    sim_df = pred_df.copy()
    results = []

    for winner, loser in zip(win_list, lose_list):

        region = df.loc[df['TeamID'] == winner, 'Region'].values[0]
        win_seed = df.loc[df['TeamID'] == winner, 'Seed'].values[0]
        lose_seed = df.loc[df['TeamID'] == loser, 'Seed'].values[0]

        results.append({
            "region": region,
            "winner": team_dict[winner],
            "loser": team_dict[loser],
            "win_seed": win_seed,
            "lose_seed": lose_seed
        })

        sim_df.loc[sim_df['TeamName'] == team_dict[winner], round_name] = team_dict[loser]
        sim_df.loc[sim_df['TeamName'] == team_dict[loser], round_name] = team_dict[winner]
        sim_df.loc[sim_df['TeamName'] == team_dict[loser], round_map[round_name]] = 'Out'

    if round_name == 'Play-in':
        sim_df[round_name] = sim_df[round_name].fillna('Bye')

    return sim_df, results
        
# This function prints out the predictions
# It takes the results dict and the name of the round
def display_results(results, round):
    if round not in ['Play-in', 'Final Four', 'National Championship']:
        region = results[0]['region']
        st.markdown(f"##### {round} ({region})")
        # st.markdown(f"#### {region}")
        st.write("")
        for r in results:
            st.write(
                f"{r['win_seed']} {r['winner']} def. "
                f"{r['lose_seed']} {r['loser']}"
            )
    elif round == 'Play-in':
        st.markdown(f"### {round}")
        st.write("")
        for r in results:
            st.write(
                f"**{r['region']}**: "
                f"{r['win_seed']} {r['winner']} def. "
                f"{r['lose_seed']} {r['loser']}"
            )
    else: 
        st.markdown(f"### {round}")
        st.write("")
        for r in results:
            st.write(
                f"{r['win_seed']} {r['winner']} def. "
                f"{r['lose_seed']} {r['loser']}"
            )

#Setting wide layout so title can fit on one line
st.set_page_config(layout="wide")

#Bringing in dataframes
#This one has a row for each team that includes the year, the team ID, team name, gender, seed and region
tourney_teams = pd.read_csv('data/tournament26.csv')
#We might not end up needing this one
tourney_results = pd.read_csv('data/2026_NCAA_Results.csv')

#Tourney results came in missing two teams
#One-off code to fill in the missing rows
#Even though as we just said we might not end up using this ground-truth results df
furman_row = {
    'Gender': 'M',
    'TeamName': 'Furman',
    'Opp1': 'Connecticut',
    'Opp2': 'Out',
    'Opp3': 'Out',
    'Opp4': 'Out',
    'Opp5': 'Out',
    'Opp6': 'Out',
    'Champ': 'Out'
}

queens_row = {
    'Gender': 'M',
    'TeamName': 'Queens NC',
    'Opp1': 'Purdue',
    'Opp2': 'Out',
    'Opp3': 'Out',
    'Opp4': 'Out',
    'Opp5': 'Out',
    'Opp6': 'Out',
    'Champ': 'Out'
}

# Insert Furman at index 15
tourney_results = pd.concat([
    tourney_results.iloc[:15],
    pd.DataFrame([furman_row]),
    tourney_results.iloc[15:]
], ignore_index=True)

# Insert Queens NC at index 67
tourney_results = pd.concat([
    tourney_results.iloc[:67],
    pd.DataFrame([queens_row]),
    tourney_results.iloc[67:]
], ignore_index=True)

########## SESSION STATE ##########
# It's good practice to store important variables in session_state because when a button is pushed, the values of all variables reset

#Here tourney_preds is initialized as a copy of tourney_results
if "tourney_preds" not in st.session_state:
    st.session_state.tourney_preds = tourney_results.copy()

#Dataframe of tournament teams that gets pared down as we advance through each round
if "tourney_teams" not in st.session_state:
    st.session_state.tourney_teams = tourney_teams.copy()

### This block probably can be ignored
#Modifying tourney_results df so every team's results for the same round are in the same column
#This will be used as the ground-truth comparison
#We're hoping to store simulations to compare to this
if "tourney_results_26" not in st.session_state:
    st.session_state.tourney_results_26 = tourney_results.copy()

#Creating dict of Team IDs and Team Names.
#This will come in handy
#Session state probably isn't needed here but this variable isn't part of the display.
team_dict = dict(zip(tourney_teams['TeamID'], tourney_teams['TeamName']))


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
#st.write displays a message to the user
st.write("")
st.write("Upload your own Kaggle probabilities or use the built-in probabilities")
st.write("")

#The submission file
#This csv contains the string that indicates the matchup as well as the win probability of Team 1, the first team ID in the string
#We read the csv so that we have a default submission file

if "subs" not in st.session_state:
    st.session_state.subs = pd.read_csv('data/Submission_5.csv')


# Button toggles uploader visibility
if "show_uploader" not in st.session_state:
    st.session_state.show_uploader = False

#Here, the user has the option to upload his or her own submission file by pressing an "Upload Probabilities" button
if st.button("Upload Probabilities"):
    st.session_state.show_uploader = True

# Show uploader only after button click
if st.session_state.show_uploader:

    uploaded_file = st.file_uploader(
        label="Import your file",
        type="csv"
    )

    if uploaded_file is not None:

        subs = pd.read_csv(uploaded_file)

        #Here we check that the uploaded submission file is valid
        #Any problems get appended to this list
        #The error strings should be self-explanatory
        errors = []

        #It has to contain these two specific columns
        expected_cols = ['ID', 'Pred']

        if subs.columns.to_list() != expected_cols:
            errors.append("Columns must be ['ID', 'Pred']")

        else:

            if subs['ID'].astype(str).str.len().min() != 14:
                errors.append("Some IDs are shorter than 14 characters")

            if subs['ID'].astype(str).str.len().max() != 14:
                errors.append("Some IDs are longer than 14 characters")

            if not is_numeric_dtype(subs['Pred']):
                errors.append("Pred column must be numeric")

            else:

                if subs['Pred'].max() > 1:
                    errors.append("Pred values cannot exceed 1")

                if subs['Pred'].min() < 0:
                    errors.append("Pred values cannot be below 0")

            if len(subs) != 132133:
                errors.append("Incorrect number of rows")

        if errors:
            #Default submission file is used if anything is in the errors list
            st.error("Invalid file. Using default file.")

            for error in errors:
                st.write(f"- {error}")

        else:

            st.session_state.subs = subs
            st.success("File uploaded successfully")
   

#Select men's or women's tournament
st.write("")
st.write("Select your tournament")
st.write("")

#Columns for each button, so they're on the same latitude over two columns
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
    st.write(f"**You have selected the {gender.lower()}'s tournament**")
    #Single-letter gender variable
    gender_code = gender[0].upper()

    #Filter dataframes by gender (can only do this with tournament teams and results)
    st.session_state.tourney_teams = st.session_state.tourney_teams[st.session_state.tourney_teams['Gender'] == gender_code]
    st.session_state.tourney_preds = st.session_state.tourney_preds[st.session_state.tourney_preds['Gender'] == gender_code]

    #Before tournament simulation, order the tourney_teams dataframe by region and seed so that opponents stay on consecutive rows as the tournament goes on
    st.session_state.tourney_teams['Region'] = pd.Categorical(st.session_state.tourney_teams['Region'], categories = region_order, ordered = True)
    st.session_state.tourney_teams['Seed'] = pd.Categorical(st.session_state.tourney_teams['Seed'], categories = seed_bracket_order, ordered = True)

    st.session_state.tourney_teams = st.session_state.tourney_teams.sort_values(by = ['Region', 'Seed', 'TeamID']).reset_index(drop = True)

    #Filtering for same seeds in any region to create play-in games
    seed_counts = (
    st.session_state.tourney_teams
    .groupby(['Region', 'Seed'])
    .size()
    .reset_index(name='Count')
)
    # We know that any teams that have the same seed in the same region are play-in opponents
    play_in_seeds = seed_counts[seed_counts['Count'] > 1]
    play_in_seeds = play_in_seeds.drop(columns = ['Count'])

    #Right merge with tourney teams so that we have all the columns for the play-in teams
    play_in_teams = pd.merge(st.session_state.tourney_teams, play_in_seeds, on = ['Region', 'Seed'], how = 'right')
    play_in_list = play_in_teams['TeamName'].to_list()

    #Now we start working on that tourney_results_26 df
    #Once again, this probably can be bypassed as we'll probably drop this code later
    ##### Pick up the comments again where it says TOURNAMENT PREDICTIONS
    # Filter by gender
    st.session_state.tourney_results_26 = st.session_state.tourney_results_26[st.session_state.tourney_results_26['Gender'] == gender_code]

    # Insert Play-in column only if it doesn't exist
    if 'Play-in' not in st.session_state.tourney_results_26.columns:
        insert_at = st.session_state.tourney_results_26.columns.get_loc('Opp1')
        st.session_state.tourney_results_26.insert(insert_at, 'Play-in', np.nan)

    # Rename columns
    st.session_state.tourney_results_26 = st.session_state.tourney_results_26.rename(columns={
        'Opp1': 'Round_1',
        'Opp2': 'Round_2',
        'Opp3': 'Round_3',
        'Opp4': 'Round_4',
        'Opp5': 'Round_5',
        'Opp6': 'Round_6'
    })

    #Now let's fill in the Play-in value for the play-in teams
    #First we'll just use Round_1 value for everybody, but if team wasn't in play-in, it gets changed to 'Bye'
    st.session_state.tourney_results_26['Play-in'] = st.session_state.tourney_results_26['Round_1']

    st.session_state.tourney_results_26.loc[
        ~st.session_state.tourney_results_26['TeamName'].isin(play_in_list),
        'Play-in'
    ] = 'Bye'

    #Now since no play-in teams make it past Round 4, we shift column values to the left for them
    cols = ['Round_1', 'Round_2', 'Round_3', 'Round_4', 'Round_5']

    #This gives us just play-in teams
    mask = st.session_state.tourney_results_26['Round_1'] == st.session_state.tourney_results_26['Play-in']

    st.session_state.tourney_results_26.loc[mask, cols] = (
        st.session_state.tourney_results_26.loc[mask, cols].shift(-1, axis=1)
    )

    #Filling resulting None values in Round_5 with 'Out'
    st.session_state.tourney_results_26['Round_5'] = st.session_state.tourney_results_26['Round_5'].fillna('Out')

    #Starting tourney prediction df with first column, then emptying out the rest
    #This is a copy of tourney_results_26 that will be hollowed out and filled with predictionse
    #This df will have the same structure as the ground-truth df, but will indicate predictions

    # tourney_preds = tourney_results_26.copy()
    st.session_state.tourney_preds[['Play-in', 'Round_1', 'Round_2', 'Round_3', 'Round_4', 'Round_5', 'Round_6', 'Champ']] = np.nan
    # st.session_state.tourney_preds = st.session_state.tourney_preds.drop(columns = []'Opp1', 'Opp2', 'Opp3', 'Opp4', 'Opp5', 'Opp6')
    st.session_state.tourney_preds = st.session_state.tourney_preds[['Gender', 'TeamName', 'Play-in', 'Round_1', 'Round_2', 'Round_3', 'Round_4', 'Round_5', 'Round_6', 'Champ']]

    rounds = ['Play-in', 'Round_1', 'Round_2', 'Round_3', 'Round_4', 'Round_5', 'Round_6']

    round_map = {
    'Play-in': 'Round_1',
    'Round_1': 'Round_2',
    'Round_2': 'Round_3',
    'Round_3': 'Round_4',
    'Round_4': 'Round_5',
    'Round_5': 'Round_6',
    'Round_6': 'Champ'
}

    round_name_map = {
    'Play-in': 'Play-in',
    'Round_1': 'First Round',
    'Round_2': 'Second Round',
    'Round_3': 'Sweet Sixteen',
    'Round_4': 'Elite Eight',
    'Round_5': 'Final Four',
    'Round_6': 'National Championship'
}
    ##### TOURNAMENT PREDICTIONS #####
    # This is the main purpose of the app
    #First we predict play-in, and that's displayed in one column since it was only four games in 2026
    # Starting in 2027 we'll probably be displaying play-ins over 4 columns since it will be expanded to 12 games
    # We run a for loop for the first round through Elite Eight, which are displayed over 4 columns because action is taking place in all four regions 
    # Then we run another for loop for the Final Four and national championship game
    if st.button('Predict Tournament'):
        matchup_rows = get_matchup_rows(play_in_teams, st.session_state.subs)
        winners, losers = simulate_games(matchup_rows)

        #Feed winners and losers list to the function.
        st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, 'Play-in')
        #Use results output from the function to display the results and indicate it's the play-in tournament
        display_results(results, 'Play-in')
        #Filter the losing teams out of the tourney_teams dataframe
        st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]

        #Displaying first round through Elite Eight in four columns
        for round_name, round_num in [('First Round', 'Round_1'), ('Second Round', 'Round_2'), ('Sweet Sixteen', 'Round_3'), ('Elite Eight', 'Round_4')]:
            region_names = list(st.session_state.tourney_teams['Region'].unique())
            #Four columns?
            col1, col2, col3, col4 = st.columns(4)
            col_list = [col1, col2, col3, col4]
            # We use the list of region names to create a temp df that we use to run predictions in one region at a time
            for i in range(4):
                #This loops through each of the four colums so that results for a different region are displayed in each column
                with col_list[i]:
                    temp_df = st.session_state.tourney_teams.loc[st.session_state.tourney_teams['Region'] == region_names[i]]
                    matchup_rows = get_matchup_rows(temp_df, st.session_state.subs)
                    winners, losers = simulate_games(matchup_rows)
                    st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, round_num)
                    display_results(results, round_name)
                    st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]
        
        #Final Four loop
        for round_name, round_num in [('Final Four', 'Round_5'), ('National Championship', 'Round_6')]:
            matchup_rows = get_matchup_rows(st.session_state.tourney_teams, st.session_state.subs)
            winners, losers = simulate_games(matchup_rows)
            st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, round_num)
            display_results(results, round_name)
            st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]

### The actionable part of the code ends here ###
    
# one-off code to create an alternate submission file
# rng = np.random.default_rng(42)

# strength = st.session_state.subs['Pred'] * (1 - st.session_state.subs['Pred'])

# noise = rng.normal(0, 0.15 * strength)

# alt_probs = np.clip(st.session_state.subs['Pred'] + noise, 0.01, 0.99)

# alt_subs = st.session_state.subs.copy()
# alt_subs['Pred'] = alt_probs

# alt_subs.to_csv("data/Alternate_Submission.csv", index=False)

# st.write("Alternate submission file created.")

        #Setting value for national champ
        # nat_champ = st.session_state.tourney_teams.reset_index(drop = True).loc[0, 'TeamName']
        # st.session_state.tourney_preds.loc[st.session_state.tourney_preds['TeamName'] == nat_champ, 'Champ'] = 'Champ'
        # st.session_state.tourney_preds = st.session_state.tourney_preds.fillna('Out')

        # st.write(st.session_state.tourney_results_26)
        # st.write(st.session_state.tourney_preds)

        # preds_outs = (st.session_state.tourney_preds == 'Out').sum().sum()
        # results_outs = (st.session_state.tourney_results_26 == 'Out').sum().sum()

        # st.write(f"{results_outs}, {preds_outs}")

        # if preds_outs == results_outs:
        #     st.write("Prediction results match tournament results.")
        # else:
        #     st.write("Mismatch detected.")