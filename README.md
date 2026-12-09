# Little Model

**Play:** https://nihin22.github.io/little-model/

A pixel-art browser game about an AI that learns from the people who use it, and gradually takes over their work. Over half a year (January to June), three colleagues book the bank lines for their own office, and each office has an AI assistant that learns from its user: Ida is careful, Bo is always busy, and the third colleague is the player. The same kinds of bills arrive in all three offices.

- **January:** the player books every line; each booking is a training example.
- **February:** the AI suggests an account for every line, with how sure it is and why; the player keeps or corrects it.
- **March to June:** the AI books every line it is sure enough about on its own (the player chooses 50%, 70% or 90%), so the player's inbox shrinks as it learns. At month-end the player can check the AI's own bookings: it costs time, but unchecked mistakes become training data.
- **Events:** a quarterly VAT return in March (only a quarter of the VAT on restaurant bills may be deducted, so wrong accounts give a wrong VAT return), new suppliers in April, and in May Bo asks for help cleaning his AI's training data.
- **June audit:** share of the work done by each AI, hours saved after rework, lines and money booked to the wrong account, VAT error and the auditor's findings.

**Inside the AIs** can be opened at any time: it shows, for each account, the words the AI has seen there and how often (its learnt weights), marks words linked to the wrong account in red, and highlights what it learnt last. A learning curve shows each AI's accuracy after every example.

## It is real machine learning

Each AI is a small multinomial Naive Bayes classifier, written in a few lines of JavaScript. It learns which words in the bank text, and which amount sizes, go with which account, and it is retrained after every example. The meters and the learning curve show each AI's accuracy on 44 test transactions it never trains on. The smoothing constant is 0.2. It is not a language model; those cannot be trained in a game.

With a careful player who checks the AI's bookings, the player's AI does about half of all the work over the six months and 15 of 18 lines in June, with no wrong bookings. Bo's AI also books a lot on its own, but about 70 of 88 lines are wrong, and the rework costs more time than the AI saved. All three AIs use exactly the same algorithm: the only difference is their training data and whether anyone checks the AI.

## What it teaches

- Garbage in, garbage out: an AI learns the habits of the person who labels its data, mistakes included.
- Feedback loops and automation bias: accepting suggestions without checking turns the AI's mistakes into new training data.
- Human in the loop: corrections give the AI good examples exactly where it is weak.
- Clean data: fixing wrong labels can improve a model a lot without any new data.
- Too few examples: even a well-trained AI makes mistakes on things it has seen only once or twice.

## Files

- `index.html`: the whole game (HTML, CSS, JavaScript, canvas pixel art). `index.html?auto=careful` or `?auto=lazy` plays the half year automatically and jumps to the audit, for testing; `?alpha=` changes the smoothing.
- `streamlit_app.py`: belongs to an earlier version of the game (talking to a model with sycophancy traits) and is not linked from the current game.

Self-defined case for *AI in Accounting and Business* (SDU, autumn 2026), built with Claude Code.
