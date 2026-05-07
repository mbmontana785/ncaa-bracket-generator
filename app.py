import numpy as np
import pandas as pd
import streamlit as st

rng = None #random seed generator for the game_simulation function

#Region order
#The Final Four will be the winners of the first and second regions in one game and the third and fourth in the other
#This is the men's regions followed by the women's regions

region_order = ['East', 'South', 'Midwest', 'West', 'Fort Worth 1', 'Sacramento 4', 'Sacramento 2', 'Fort Worth 3']

#The order that the seeds are arranged in a bracket
#The idea is for winners to remain on consecutive rows in later rounds

seed_bracket_order = [1, 16, 8, 9, 5, 12, 4, 13, 6, 11, 3, 14, 7, 10, 2, 15]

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
    if rng is None:
        rng = np.random.default_rng()

    winners = []
    losers = []

    for _, row in preds.iterrows():
        wins = sum(rng.random() < row['Pred'] for _ in range(3))

        if wins >= 2:
            winners.append(int(row['ID'][5:9]))
            losers.append(int(row['ID'][10:14]))
        else:
            winners.append(int(row['ID'][10:14]))
            losers.append(int(row['ID'][5:9]))

    return winners, losers

def update_tourney_preds(win_list, lose_list, team_df, pred_df, team_dict, round_name):
    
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
        
def display_results(results, round):
    if round not in ['Play-in', 'Final Four', 'National Championship']:
        region = results[0]['region']
        st.markdown(f"### {round} ({region})")
        st.write("")
        for r in results:
            st.write(
                f"{r['win_seed']} {r['winner']} def. "
                f"{r['lose_seed']} {r['loser']}"
            )
    else:
        st.markdown(f"### {round} results")
        st.write("")
        for r in results:
            st.write(
                f"**{r['region']}**: "
                f"{r['win_seed']} {r['winner']} def. "
                f"{r['lose_seed']} {r['loser']}"
            )

#Setting wide layout so title can fit on one line
st.set_page_config(layout="wide")

#Bringing in dataframes
subs = pd.read_csv('data/Submission_5.csv')
tourney_teams = pd.read_csv('data/tournament26.csv')
tourney_results = pd.read_csv('data/2026_NCAA_Results.csv')

#Tourney results came in missing two teams
new_rows = [
    {'Gender': 'M', 'TeamName': 'Queens NC', 'Opp1': 'Purdue', 'Opp2': 'Out', 'Opp3': 'Out', 'Opp4': 'Out', 'Opp5': 'Out', 'Opp6': 'Out', 'Champ': 'Out'},
    {'Gender': 'M', 'TeamName': 'Furman', 'Opp1': 'Connecticut', 'Opp2': 'Out', 'Opp3': 'Out', 'Opp4': 'Out', 'Opp5': 'Out', 'Opp6': 'Out', 'Champ': 'Out'}
]

tourney_results = pd.concat([tourney_results, pd.DataFrame(new_rows)], ignore_index = True)

tourney_results['TeamName'] = tourney_results['TeamName'].str.strip()

#Here tourney_preds is initialized as a copy of tourney_results
if "tourney_preds" not in st.session_state:
    st.session_state.tourney_preds = tourney_results.copy()

if "tourney_teams" not in st.session_state:
    st.session_state.tourney_teams = tourney_teams.copy()



#Modifying tourney_results df so every team's results for the same round are in the same column
#This will be used as the ground-truth comparison
#We're hoping to store simulations to compare to this
if "tourney_results_26" not in st.session_state:
    st.session_state.tourney_results_26 = tourney_results.copy()

#Creating dict of Team IDs and Team Names.
team_dict = dict(zip(tourney_teams['TeamID'], tourney_teams['TeamName']))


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
    st.write(f"**You have selected the {gender.lower()}'s tournament**")
    gender_code = gender[0].upper()

    #Filter dataframes by gender (can only do this with tournament teams and results)
    st.session_state.tourney_teams = st.session_state.tourney_teams[st.session_state.tourney_teams['Gender'] == gender_code]
    st.session_state.tourney_preds = st.session_state.tourney_preds[st.session_state.tourney_preds['Gender'] == gender_code]

    #Before tournament simulation, order the tourney_teams dataframe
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
    play_in_seeds = seed_counts[seed_counts['Count'] > 1]
    play_in_seeds = play_in_seeds.drop(columns = ['Count'])

    #Right merge with tourney teams so that we have all the columns for the play-in teams
    play_in_teams = pd.merge(st.session_state.tourney_teams, play_in_seeds, on = ['Region', 'Seed'], how = 'right')
    play_in_list = play_in_teams['TeamName'].to_list()

    #Now we start working on that tourney_results_26 df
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

    if st.button('Predict Tournament'):
        matchup_rows = get_matchup_rows(play_in_teams, subs)
        winners, losers = simulate_games(matchup_rows)
        # st.markdown("### Play-in results")
        # st.write("")
        #Filtering losers out of tourney_teams dataframe
        #I think we can do this before displaying preds
        

        st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, 'Play-in')
        display_results(results, 'Play-in')
        st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]

        # st.write(st.session_state.tourney_teams)

        #Next we should separate tourney teams into four regions

        for round_name, round_num in [('First Round', 'Round_1'), ('Second Round', 'Round_2'), ('Sweet Sixteen', 'Round_3'), ('Elite Eight', 'Round_4')]:
            region_names = list(st.session_state.tourney_teams['Region'].unique())
            #Four columns?
            col1, col2, col3, col4 = st.columns(4)
            col_list = [col1, col2, col3, col4]
            for i in range(4):
                with col_list[i]:
                    temp_df = st.session_state.tourney_teams.loc[st.session_state.tourney_teams['Region'] == region_names[i]]
                    matchup_rows = get_matchup_rows(temp_df, subs)
                    winners, losers = simulate_games(matchup_rows)
                    st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, round_num)
                    display_results(results, round_name)
                    st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]
        
        #Final Four loop
        for round_name, round_num in [('Final Four', 'Round_5'), ('National Championship', 'Round_6')]:
            matchup_rows = get_matchup_rows(st.session_state.tourney_teams, subs)
            winners, losers = simulate_games(matchup_rows)
            st.session_state.tourney_preds, results = update_tourney_preds(winners, losers, st.session_state.tourney_teams, st.session_state.tourney_preds, team_dict, round_num)
            display_results(results, round_name)
            st.session_state.tourney_teams = st.session_state.tourney_teams[~st.session_state.tourney_teams['TeamID'].isin(losers)]


        # Printing game results and updating tourney preds df
        # Since we don't know the winners' next opponents, we're just filling in opponent names
        # for i in range(len(winners)):
        #     region = play_in_teams.loc[play_in_teams['TeamID'] == winners[i], 'Region'].values[0]
        #     win_seed = play_in_teams.loc[play_in_teams['TeamID'] == winners[i], 'Seed'].values[0]
        #     lose_seed = play_in_teams.loc[play_in_teams['TeamID'] == losers[i], 'Seed'].values[0]
        #     st.write(f"**{region}**: {win_seed} {team_dict[winners[i]]} def. {lose_seed} {team_dict[losers[i]]}")
        #     st.session_state.tourney_preds.loc[st.session_state.tourney_preds['TeamName'] == team_dict[winners[i]], 'Play-in'] = team_dict[losers[i]]
        #     st.session_state.tourney_preds.loc[st.session_state.tourney_preds['TeamName'] == team_dict[losers[i]], 'Play-in'] = team_dict[winners[i]]
        #     st.session_state.tourney_preds.loc[st.session_state.tourney_preds['TeamName'] == team_dict[losers[i]], 'Round_1'] = 'Out'
        #     st.session_state.tourney_preds['Play-in'] = st.session_state.tourney_preds['Play-in'].fillna('Bye')
            
    # if st.button("Show All Predictions"):
    #     st.write(st.session_state.tourney_preds)

    #After play-in, the rest of the rounds should be a loop
    # for i in range(0, len_rounds):
    #     if st.button(f"Predict {rounds[i]}"):

    

    # st.write("")
    # st.write("""
    # Tournament teams after elimination of play-in losers. It should only be 64 teams now with no repeated seeds in any region.
    # """)
    # st.write(tourney_teams)

    # matchup_rows = get_matchup_rows(tourney_teams, subs)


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