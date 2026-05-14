# NCAA Bracket Generator

A Streamlit app for generating NCAA tournament brackets from Kaggle March Madness submission probabilities.

In the Kaggle Machine Learning Mania competition, competitors generate probabilities for every possible NCAA men's and women's tournament matchup. When it comes to playing NCAA Tournament brackets, however, these probabilities don't work very well.

<img width="1062" height="655" alt="Screenshot 2026-05-10 151019" src="https://github.com/user-attachments/assets/4e014512-f77a-4117-a2f2-e652cd5acb42" />

## How the NCAA Tournaments work

* The NCAA Tournament, also called March Madness, is a 64-team college basketball tournament (technically 68 teams, and beginning in 2027 it will be 76 teams). There is a men's tournament and a women's tournament.

* The 64 teams are divided into four regions. It isn't necessarily the regions where the schools are located, but the region where the tournament games are being played.

* The teams in each region are "seeded." A No. 1 seed is considered the strongest team in the region, and the strength goes in descending order all the way to the No. 16 seed.

* In the first round, the No. 1 seed (considered the "higher" seed even though it's a lower number) plays against the No. 16 seed, the No. 2 seed plays against the No. 15 seed, and the seed matchups continue in that pattern (3-14, 4-13, 5-12, 6-11, 7-10, 8-9).

* Since the men's tournament went to a 64-team format in 1985, a 16 seed has defeated a 1 seed only twice. These "upsets" get a little more frequent as the seed gap narrows. The 8-9 games are basically coin flips.

* Going by the model-generated probabilities in my Kaggle submission file, most of the higher-seeded teams were predicted to win not only in the first round but throughout the tournament. A couple of 9s were predicted to beat 8s and a 5 beat a 4 in a later round, but other than that all my predictions were "chalk," meaning the higher seed was predicted to win. **However, it never works out that way in the NCAA Tournament.** 

* To simulate the inherent randomness of the NCAA Tournament while still respecting probabilities that stronger teams will win, we use the numpy random function, run three Bernoulli trials for each game and take the best-of-three as the outcome.

* As shown above, users have the option of uploading their own Kaggle submissions, but they must be in the same format mandated by the Kaggle competition. If a user doesn't have a submission file, the default probabilities (mine) are used.

* Choose men's or women's tournament. Press the Predict Tournament button and the predictions are generated, starting with the Play-in games all the way through the national championship game. Rounds and regions are indicated throughout (see below).

* Obviously this is after the fact. These are "predictions" for the 2026 tournaments, which have already happened. **Next year, we hope to be able to do this live for the 2027 Tournament** so that users can take the predictions and fill out their brackets.

### Future Work

* This is obvious, but as soon as Selection Sunday 2027 is finished, the tournament26.csv file in the data folder will have to be replaced with a similar one for the 2027 tournaments.

* Add functionality that enables users to store their predictions each time so that they can get a scoring distribution (using something like ESPN bracket contest scoring) and see how well their Kaggle probabilities translate to predicting the tournaments.

<img width="1535" height="843" alt="Screenshot 2026-05-10 151156" src="https://github.com/user-attachments/assets/cb9192c5-6e80-4b13-bdcc-581b4d435d69" />

<img width="1525" height="547" alt="Screenshot 2026-05-10 151220" src="https://github.com/user-attachments/assets/1cf5984b-fd9b-4779-804a-f4bdd93d7fd4" />
