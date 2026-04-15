# NCAA Bracket Generator

A Streamlit app for generating NCAA tournament brackets from Kaggle March Madness submission probabilities.

## How the NCAA Tournaments work

* The NCAA Tournament, also called March Madness, is a 64-team college basketball tournament (technically 68 teams, but more on that later). There is a men's tournament and a women's tournament.

* The 64 teams are divided into four regions. It isn't necessarily the regions where the schools are located, but the region where the tournament games are being played.

* The teams in each region are "seeded." A No. 1 seed is considered the strongest team in the region, and the strength goes in descending order all the way to the No. 16 seed.

* In the first round, the No. 1 seed (considered the "higher" seed even though it's a lower number) plays against the No. 16 seed, the No. 2 seed plays against the No. 15 seed, and the seed matchups continue in that pattern (3-14, 4-13, 5-12, 6-11, 7-10, 8-9).

* Since the men's tournament went to a 64-team format in 1985, a 16 seed has defeated a 1 seed only twice. These "upsets" get a little more frequent as the seed gap narrows. The 8-9 games are basically coin flips.

* Going by the model-generated probabilities in my Kaggle submission file, most of the higher-seeded teams were predicted to win not only in the first round but throughout the tournament. A couple of 9s were predicted to beat 8s and a 5 beat a 4 in a later round, but other than that all my predictions were "chalk," meaning the higher seed was predicted to win. **However, it never works out that way in the NCAA Tournament.** 

* To simulate the inherent randomness of the NCAA Tournament while still respecting probabilities that stronger teams will win, we'll use the numpy random function. We might also add a couple of guard rails here. We could "lock" No. 1 seeds into winning. The predicted probabilities of the top seeds winning is extremely high, but in most cases it might not be as high as the ground truth. In other words, No. 1 seeds have beaten No. 16 seeds about 99 percent of the time, but we might have a predicted probability of only 96 percent for a particular game. 

* Another way to regularize the noise or randomness that we get from running the numpy random function is to run it three times and take the best of three as predicted winners.

