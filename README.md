# Little Model

**Play:** https://nihin22.github.io/little-model/

A pixel-art browser game about what an AI learns from the people who train it. Three colleagues in a finance team each train their own AI to book bank transactions to the right account: Ida is careful, Bo is always busy, and the third colleague is the player. The three AIs grow side by side in glass domes in a greenhouse lab.

1. **Week 1, teach:** the player books 10 bank lines (for example `UBER *TRIP` to Travel). Each choice is a training example. After every line the game shows what the player's AI would have guessed before and after learning it. Ida's AI gets the correct accounts; Bo's AI gets his habits, such as taxis as "Other", restaurant bills as "Travel" and `GOOGLE ADS` as software.
2. **Week 2, suggest:** each AI suggests an account with how sure it is and why. Ida corrects her AI's mistakes; Bo accepts every suggestion without looking, so his AI starts learning from its own mistakes.
3. **Week 3, new suppliers:** four suppliers none of the AIs has seen (Wolt, Zoom, parking, Mailchimp), each twice: unsure the first time, confident the second, if it was taught correctly.
4. **Week 4, clean-up:** the player goes through Bo's training examples, corrects the wrong labels and retrains his AI from scratch.
5. **Week 5, autopilot:** the AIs book 24 new lines on their own.
6. **Audit:** lines right, money booked to the wrong account and the most common mistake, for Ida's AI, the player's AI and Bo's AI before and after the clean-up.

Throughout the game a **learning curve** shows each AI's accuracy on 44 test lines after every example, and a table shows **what the AIs have learnt**: which account each AI links words such as "uber", "google" or "ads" to, and how sure it is.

## It is real machine learning

Each AI is a small multinomial Naive Bayes classifier, written in a few lines of JavaScript. It learns which words in the bank text, and which amount sizes, go with which account, and it is retrained after every example. The meters and the learning curve show each AI's accuracy on 44 test transactions it never trains on. It is not a language model; those cannot be trained in a game.

With a careful player, Ida's AI and the player's AI reach about 80% on the test set and 21 of 24 lines in the audit. Bo's AI stays at about 25% and gets 4 of 24 right; 17 of its 21 wrong examples are its own accepted guesses. Cleaning his labels in week 4 takes it to 80% without a single new example. All three AIs use exactly the same algorithm: the only difference is their training data.

## What it teaches

- Garbage in, garbage out: an AI learns the habits of the person who labels its data, mistakes included.
- Feedback loops and automation bias: accepting suggestions without checking turns the AI's mistakes into new training data.
- Human in the loop: corrections give the AI good examples exactly where it is weak.
- Clean data: fixing wrong labels can improve a model a lot without any new data.
- Too few examples: even a well-trained AI makes mistakes on things it has seen only once or twice.

## Files

- `index.html`: the whole game (HTML, CSS, JavaScript, canvas pixel art). `index.html?auto=careful` or `?auto=lazy` plays the player's part automatically and jumps to the audit, for testing.
- `streamlit_app.py`: belongs to an earlier version of the game (talking to a model with sycophancy traits) and is not linked from the current game.

Self-defined case for *AI in Accounting and Business* (SDU, autumn 2026), built with Claude Code.
