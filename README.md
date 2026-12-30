# Little Model

**Play:** https://nihin22.github.io/little-model/

A pixel-art browser game about an AI that reads invoices, learns from the people who use it, and gradually takes over their work. Over half a year (January to June), three colleagues book the invoices for their own office, and each office has an AI assistant that learns from its user: Ida is careful, Bo is always busy, and the third colleague is the player. The same kinds of invoices arrive in all three offices.

The invoices are real files: 88 fictional invoices from 22 suppliers in four layouts (Danish standard, Danish modern, till receipt and English with reverse charge), delivered as PDFs from accounting systems, scanned PDFs and phone photos. The AI first **reads** each file, then **books** it to an account.

- **January:** the player books every invoice; each booking is a training example. The player also checks the amount the reader found and can correct it.
- **February:** the AI suggests an account for every invoice, with how sure it is and why; the player keeps or corrects it.
- **March to June:** the AI books an invoice on its own when the reading checks out and it is sure enough about the account (the player chooses 50%, 70% or 90%), so the player's inbox shrinks as it learns. At month-end the player can check the AI's own bookings, accounts and amounts: it costs time, but unchecked mistakes become training data.
- **Events:** a quarterly VAT return in March (only a quarter of the VAT on restaurant bills may be deducted, so wrong accounts give a wrong VAT return), new suppliers in April, and in May Bo asks for help cleaning his AI's training data.
- **June audit:** share of the work done by each AI, hours saved after rework, invoices booked to the wrong account or with a wrong amount, VAT error and the auditor's findings.

**Inside the AIs** can be opened at any time: it shows, for each account, the words the AI has seen there and how often (its learnt weights), marks words linked to the wrong account in red, and highlights what it learnt last. **Try your own invoice** reads a PDF or photo from the player's own computer (in the browser, nothing is uploaded) and shows what the player's AI would book it as.

## Reading the invoices

`reader.js` reads a file in the browser:

- **Text PDFs:** the text is taken straight from the file with pdf.js.
- **Scanned PDFs and photos:** these contain no text, only an image, so the page is read with OCR (Tesseract.js, Danish and English).
- **Fields:** supplier, date and total are found with rules (labels such as "I alt", "Beløb at betale", "TOTAL DKK", "Total amount due"; four date formats; Danish and US number formats).
- **Check:** the reading only counts as sure when the VAT is 20% of the total (25% on the net amount), or the invoice is reverse charge. Unsure readings always go to a human.

Measured on the 88 invoices: all 51 text PDFs are read correctly (about 0.15 s each). OCR gets 27 of the 37 totals on scans and photos right (1 to 2 s each, more on a slow computer); the VAT check sends all the wrong ones to a human. The rules only know these kinds of layouts, and handwriting is not supported.

## It is real machine learning

Each AI is a small multinomial Naive Bayes classifier, written in a few lines of JavaScript. It learns which words on the invoice, and which amount sizes, go with which account, and it is retrained after every example. The meters and the learning curve show each AI's accuracy on 44 test invoices it never trains on. The smoothing constant is 0.2. It is not a language model; those cannot be trained in a game.

With a careful player who checks the AI's bookings and the amounts, the player's AI does about half of all the work over the six months and 11 of 18 invoices in June, with no wrong bookings. A player who accepts everything gets an AI that books 73% on its own, but 56 of 88 invoices end on the wrong account and 10 with a wrong amount, and the rework costs more time than the AI saved. All three AIs use exactly the same algorithm: the only difference is their training data and whether anyone checks the AI.

## What it teaches

- Reading is the first risk: a perfect classifier is useless if the amount was read wrong, and simple accounting checks catch many reading errors.
- Garbage in, garbage out: an AI learns the habits of the person who labels its data, mistakes included.
- Feedback loops and automation bias: accepting suggestions without checking turns the AI's mistakes into new training data.
- Human in the loop: corrections give the AI good examples exactly where it is weak.
- Clean data: fixing wrong labels can improve a model a lot without any new data.

## Files

- `index.html`: the game (HTML, CSS, JavaScript, canvas pixel art). `index.html?auto=careful` or `?auto=lazy` plays the half year automatically and jumps to the audit, for testing; `?alpha=` changes the smoothing.
- `reader.js`: the invoice reader (pdf.js and Tesseract.js).
- `invoices/`: the 88 invoice files and `manifest.json` with the right answers (used only to score the game, never shown to the AIs).
- `tools/make_invoices.py`: generates the invoices (reportlab for PDFs, Pillow for scans and photos with noise, rotation and blur).
- `tools/reader_test.html`: reads every invoice and compares the result with the right answers.
- `streamlit_app.py`: belongs to an earlier version of the game and is not linked from the current game.

Self-defined case for *AI in Accounting and Business* (SDU, autumn 2026), built with Claude Code.

## Privacy

- No login, no cookies, no analytics. Nothing about you is stored on a server, shared or sold.
- The game runs entirely in your browser. Fonts come from Google Fonts and pdf.js and Tesseract.js from cdnjs and jsDelivr; like any website, these and GitHub Pages can see technical data such as your IP address.
- The Streamlit chat sends your messages through the app's server to Google's Gemini API (Google's terms apply). The app keeps no copy.
