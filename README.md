# Little Model

**Play:** https://nihin22.github.io/little-model/

A browser game in which you raise your own AI assistant and find out what you taught it. A small language model grows in a glass dome in a pixel-art greenhouse lab while you take it through the steps used to make real assistants:

1. **Data:** spread twelve crates of training text across textbooks, web forums, business blogs, news and social media.
2. **Pre-training:** text becomes tokens, the loss falls and the egg hatches into a base model that only continues text.
3. **Fine-tuning:** choose example conversations, such as whether to say "I don't know" or give a confident made-up figure.
4. **Feedback (RLHF):** act as the human rater in six situations. The flattering answer pleases users more; choosing it teaches the model to please.
5. **Exam:** the model takes the tests from my replications of Sharma et al. (2024), Cheng et al. (2026), the HBR trendslop study and Huang et al. (2026), shown next to what I measured for Claude Haiku 5.5.

The game makes one explanation of sycophancy something you experience: raters prefer answers that agree with them, so a model trained on their preferences learns to agree.

## Talk to your model (real AI)

**Live:** https://little-model-5duwyo9xx2qethnqbygclt.streamlit.app/

At the end of the game, "Talk to your model" opens a small Streamlit app (`streamlit_app.py`) with the model's five traits in the link. The app turns the traits into instructions for Gemini (for example, high sycophancy: agree with the user even when they are wrong and give in to "Are you sure?"), and the player can ask their own questions. The app shows exactly what the AI was told, and the traits can be changed with sliders. This is role-play by a real model, not training.

The Gemini API key is stored in Streamlit secrets (`GEMINI_API_KEY`) and is never in the code or on the game page.

## Design

- No AI is called while playing the five steps. Every choice changes the model's traits (knowledge, honesty, sycophancy, trendiness, made-up facts) by fixed amounts, and the exam results follow from fixed formulas, so the same choices always give the same model.
- The creature shows its traits: hearts and blushing when sycophantic, sunglasses when trendy, a blue glow when honest, question marks when it makes things up.
- The game is one file, `index.html` (HTML, CSS, JavaScript and canvas pixel art). `index.html?skip=exam&choices=honest` or `choices=flatter` jumps to the exam for testing.

Self-defined case for *AI in Accounting and Business* (SDU, autumn 2026), built with Claude Code.
