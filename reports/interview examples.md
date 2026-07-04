# Notion Eval Harness — Interview Prep

Three questions that will decide this project in an interview, with answers you can actually say out loud. Each has a **full answer**, a **30-second version** for when you need to be tight, and **"if they push"** follow-ups so nothing catches you off guard.

> **The one-line pitch (memorize this):**
> *"I built a scoreboard for an AI help bot — a repeatable test that grades AI answers to real Notion help questions, so I could pick a model with evidence instead of a gut feel. The headline finding: a free open model matched a paid one on quality while being twice as fast and free to run."*

---

## Q1 — "What is this project, and why did you build it?"

*This is the opener. It covers what it is, what you did, and why — layered, so you can stop early if they nod, or go deeper if they lean in.*

**Full answer:**

"It's an evaluation harness for AI answer quality. The problem I was solving is a really common one in AI products: it's easy to build a chatbot that answers from your help docs — the hard part is knowing whether it's actually giving *good* answers. Most teams eyeball a few replies, decide it 'seems fine,' and ship. That falls apart the moment you change the model or the prompt, because you have no way to tell if you made it better or quietly broke it.

So instead of building the bot first, I built the *scoreboard* first. I took 9 real Notion help articles, wrote 50 test questions by hand — each with a 'correct' reference answer and tags for difficulty and type — and built a pipeline where the bot answers all 50, and then a *second* AI grades every answer against the reference on four dimensions: is it correct, is it faithful to the docs, is it complete, and does it pass overall.

The point of all that structure is that any version of the bot now has to pass the same exam. So a decision like 'which model should we use' stops being an opinion and becomes a number."

**30-second version:**

"It's a scoreboard for an AI help bot. I wrote 50 graded questions from real Notion docs, had different models answer them, and used a second AI to grade every answer against a reference. The goal was to turn 'this feels better' into a measurable, repeatable test — so model and prompt decisions could be made with evidence."

**If they push:**

- *"Why Notion?"* → It's a product with rich, public help docs and a real support-answer use case, so I could build something realistic without needing proprietary data. The method transfers to any doc-grounded assistant.
- *"Did you build the bot or just evaluate it?"* → Both, but the bot is deliberately simple — the *interesting* work is the evaluation. In a real team the model would be someone else's; my job as a PM is knowing whether it's good enough to ship.
- *"How long did it take?"* → A focused solo build over about 5 days.

---

## Q2 — "How did you build it, and what did you find?"

*This is where you show method and judgment. The best moment here is proving you ran a controlled experiment, not a vibe check.*

**Full answer:**

"The pipeline has six stages: the docs, the 50-question exam, retrieval, the models, the AI judge, and the scoreboard. The one part worth explaining is retrieval — for each question the system pulls the most relevant snippets from the docs and hands *only those* to the model to answer from, so it can't just rely on what it already knows. That's the standard RAG setup.

I compared two models under identical conditions — GPT-4o-mini, which is paid, and Llama-3.3-70B, which I ran free through Groq. And here's the part I'm proudest of methodologically: I improved the system across three runs, but I **changed only one thing at a time** so I could attribute every gain. Run one was the baseline. In run two I *only* widened retrieval from 3 snippets to 5 — that alone lifted accuracy about 15 points, the single biggest lever. In run three I *only* rewrote the prompt to force strict grounding and say 'I don't know' when unsure — that added another 5. So I can actually say *where* the quality came from: mostly from better inputs, not a cleverer prompt.

The headline finding surprised me. On quality the two models were basically tied — the gap was 2 questions out of 50, which is inside the margin of error. But the free model was roughly twice as fast and cost nothing to run, versus the paid one. So the real decision isn't 'which is smarter' — it's 'the free model matches quality at a fraction of the cost and latency,' and that's more than enough to change what you'd ship. Without the scoreboard I'd have defaulted to the safe paid name and never known."

**30-second version:**

"Standard RAG — retrieve doc snippets, model answers from them, an AI judge scores it. I compared a paid model and a free one, and improved the system over three runs *changing one variable at a time*, so I could attribute the gains: widening retrieval was the big lever, the prompt was the polish. The finding: the two models tied on quality, but the free one was 2× faster and free — so value, not raw score, was the real story."

**If they push:**

- *"How do you know the AI judge is trustworthy?"* → I didn't take it on faith. I hand-graded 20 answers myself and checked agreement: it matched me 100% on correctness and 90% overall. The one soft spot was faithfulness at 85% — it's slightly too generous about whether a claim is really backed by the docs — so I know exactly which score to read with caution.
- *"Give me an example where the number was misleading."* → **This is your q045 story — have it ready.** "One adversarial question asked if a Free-plan user could include subpages in a PDF export. The docs only mentioned Business and Enterprise. GPT said 'I don't know' — obeying the rule to answer only from context. Llama *inferred* 'so, not on Free' and scored the point. It guessed right that time — but that same willingness to guess is exactly what makes it riskier when a guess would be wrong. For a support bot, a confident wrong answer costs the user more than an honest 'I don't know.' So the raw score can quietly reward the more dangerous behavior. The metric ranks; product judgment decides."
- *"What does 'faithfulness' mean vs 'correctness'?"* → Correctness is 'does it match the reference answer.' Faithfulness is 'is every claim actually supported by the retrieved docs, or did the model make something up.' A model can be correct by luck and unfaithful at the same time — that's why I score them separately.

---

## Q3 — "What are the weaknesses, and what would you do next?"

*The most important question for signaling seniority. Volunteer the flaws before they find them — as next steps, not confessions.*

**Full answer:**

"A few, and they're the reason I'd treat this as a confident *relative* call, not a certified absolute score.

First, the judge shares a model family with one of the contestants — GPT is grading answers that include GPT's own. Models can favor their own outputs, so that's a real bias. The saving grace is that GPT still *lost*, so a judge tilted toward GPT only makes the free-model result more credible — but I'd fix it by adding a second, independent judge to cross-check.

Second, the quality gap between the two models is within noise — 2 questions out of 50 — so I'm careful never to oversell it as 'Llama is more accurate.' The cost and speed gaps, on the other hand, are large and real.

Third, I reused the same 50 questions across all three runs, so there's some risk I tuned the prompt to *those* questions. A held-out test set would rule that out.

And fourth — the one I find most interesting — I measure the whole pipeline end to end, but I don't yet separate a *retrieval* failure from a *generation* failure. My question set records which doc each answer should come from, so the next build is a retrieval hit-rate metric: did we even fetch the right document before blaming the model? That's where I'd invest next, because in RAG systems retrieval quality usually dominates.

The honest framing is: none of these are surprises. They're known gaps I can name and prioritize — which is the whole point of having a scoreboard in the first place."

**30-second version:**

"Three things I'd fix: the judge shares a family with one model, so I'd add an independent second judge; the quality gap is within noise, so I only lean on the cost and speed wins, which are real; and I don't yet separate retrieval failures from generation failures — that's my next build, since in RAG the retrieval is usually where the leverage is. They're known gaps, not surprises."

**If they push:**

- *"Isn't using AI to grade AI circular?"* → It's a real risk, which is why I validated it against my own human grades before trusting it at scale, and why I'd add a second judge. But the alternative — a human grading every answer on every run — doesn't scale, and the whole value of a harness is that you can re-run it cheaply every time you change something.
- *"This is synthetic — no real users. Why does it matter?"* → Fair. The bot and questions are a stand-in. But the *method* is the deliverable: this is exactly how I'd make a model-selection or prompt decision on a real product, with real usage data feeding the question set. In production I'd seed the golden set from actual support tickets and low-rated conversations.
- *"What would you do with 2 more weeks?"* → Retrieval hit-rate metric, a held-out question set, a second judge, and I'd add cost-and-latency into the pass/fail bar — because 'good enough and 2× faster' can beat 'slightly better and slow' for a support product.

---

## Cheat sheet — numbers to have memorized

| Thing | Number |
|---|---|
| Test questions (hand-written, tagged) | **50** across 9 real Notion docs |
| Models compared | **GPT-4o-mini** (paid) vs **Llama-3.3-70B** (free, via Groq) |
| Judge dimensions | correctness · faithfulness · completeness · overall |
| Judge ↔ human agreement (20 hand-graded) | **100%** correctness · **90%** overall · 85% faithfulness |
| Accuracy climb (GPT / Llama) over 3 runs | 60→76→82 / 68→82→86 |
| Biggest lever | retrieval **3→5 chunks** = ~+15 pts |
| Prompt rewrite | ~+5 pts (the polish) |
| Final quality | effectively **tied** (2 questions of 50 = noise) |
| Cost per 50-question run | GPT ~**$0.009** · Llama **$0** |
| Speed (median latency) | GPT ~**1.6s** · Llama ~**0.7s** (~2× faster) |

**Three phrases worth landing:**
1. *"I built the scoreboard first."*
2. *"I changed one thing at a time, so I could attribute every gain."*
3. *"The metric ranks; product judgment decides."*
