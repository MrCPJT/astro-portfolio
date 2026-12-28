---
title: "Kintel: Keeping Up With a Kaggle Competition"
company: "Independent project"
startDate: "2026-09-25"
updated: "2026-12-26"
domain: "Data engineering and LLM agents"
summary: "A pipeline that collects a Kaggle competition's forum, notebooks and leaderboard into SQLite, checks notebook scores and uses Claude to brief me on what changed."
outcome: "It runs unattended on every competition I track, and a catch-up became one report and one briefing to read instead of the whole forum."
thumbnail: "/sprites/projects/kintel.png"
hero:
  src: "/figures/projects/kintel/hero.webp"
  still: "/figures/projects/kintel/hero.png"
  alt: "A fox and a robot compare a notebook and a printed briefing beneath a Kaggle leaderboard beside a gold trophy."
  width: 368
  height: 88
technologies:
  [
    "Python",
    "SQLite",
    "DuckDB",
    "Kaggle API",
    "Meta Kaggle",
    "Claude Code",
    "Claude Haiku",
    "launchd",
    "uv",
    "pytest",
  ]
---

## Project Summary

A Kaggle competition runs for weeks, and most of what happens in it is written down in public. Competitors post results and tricks in the forum, the organisers (called hosts) answer questions about the rules, and public notebooks show working code with a leaderboard score attached. Reading all of it every day takes longer than competing, and most of it is noise.

Kintel collects that material into one database and turns it into two things to read. A scheduled job writes a report from fixed rules every six hours, and a Claude Code command turns the latest report and the new forum posts into a briefing. The job runs unattended on every competition I track, and a catch-up became one report and one briefing to read instead of the whole forum.

---

## Introduction

**Kaggle competitions.** On Kaggle, teams train models for a shared task and are ranked on a public leaderboard while the competition runs. Around the leaderboard sits a forum and a library of public notebooks, and a popular competition produces hundreds of forum topics and over a thousand notebooks.

**Why keeping up is hard.** Volume is the first problem, since many of those notebooks are near-copies of a few originals. Scores are the second. A notebook's public score arrives a day or more after it runs, and Kaggle's documented API never returns it. An early attempt to infer scores by timing runs against the leaderboard marked a notebook that did have a score as unscored for three days. The third is noise. The same files can score differently each time they are submitted (one set ranged from 0.10 to 0.22 over 26 submissions), so a single score is one random draw. A notebook that scores higher once may only have been lucky, and a forum post that reports one good score says little on its own.

**What Kintel does differently.** Kintel splits the work by what each part is good at. Code does the collecting, matching and arithmetic, because those need to be exact and repeatable. Language models read the forum posts and write the briefing, which fixed rules cannot do, and what they extract from each post is stored so that no post has its claims extracted twice.

## Method

Kintel has two halves, a scheduled job and a `/catchup` session that I start. A bundle is the set of files behind a submission, and lineage records which notebooks were copied from which.

![Diagram of kintel in two lanes. Meta Kaggle is loaded into a SQLite store by hand, once a competition has finished. Every six hours, with no language model, the Kaggle API and notebook pages feed the store, which feeds the bundles and then a rule-based report. In a /catchup session, Haiku subagents read forum posts from the store and send claims back, the store feeds notebook lineage and then a digest, and Claude writes the briefing from the digest and the report.](/figures/projects/kintel/pipeline-light.svg "Code gathers and checks the evidence. Language models read the forum posts and write the briefing.")

**Collecting.** Each run pulls new forum threads, notebooks and the leaderboard through the Kaggle API, starting from the last fetch. Forum, notebook and leaderboard responses from the API are saved to disk, so much of the database can be rebuilt without fetching again. Kaggle rate-limits the whole account, so the collector makes one call at a time from a single process.

**Joining to Meta Kaggle.** Meta Kaggle is Kaggle's public dump of its own data. Once a competition has finished, I run a command that has DuckDB filter the dump to that competition and load it beside the live tables. This gives exact user ids, every submission with its source notebook, and a leaderboard rebuilt for each day. A running competition has nothing in Meta Kaggle yet, so to see where a forum poster ranks, Kintel matches forum names to leaderboard names through notebook authors, solo team names and a weekly copy of Kaggle's user list. For a finished competition, a `check` command reports how well the API data and Meta Kaggle agree, so a bad join shows up as a number and not as a wrong briefing.

**Checking notebook scores.** Scores come from two undocumented endpoints, the addresses that Kaggle's own notebook pages call for their data, which work without signing in once a request to the home page sets a cookie. Kintel checks up to 100 notebooks in order of Kaggle's score ranking and stops after five in a row with no score. It asks for the score of each of their runs once, and again while a run is under four days old and still unscored, which catches late scores without polling old runs forever.

**Tracing notebook families.** Each notebook's code is split into blocks of consecutive non-blank lines, and each distinct block is stored once under its hash, a short fingerprint of its text. Short blocks and blocks found in more than a fifth of notebooks are ignored, because imports and boilerplate say nothing about where a notebook came from. A notebook's parent is the earlier notebook that shares the most of its remaining code, as long as that is at least half. Following parents back leads from a hundred forks to the one original worth reading.

**Pooling repeat submissions.** When one of those runs has been submitted to the leaderboard, Kintel downloads its `submission.zip`, the files that Kaggle scores, as long as it is no larger than 5 MiB. It then hashes their paths and contents without unpacking or running anything. The same files submitted from different notebooks get the same hash, so their scores pool into repeat draws of one bundle. The spread of those draws gives the leaderboard's noise level, and bundles are ranked by their mean draw, never their best one. Each bundle also links to the most similar earlier bundle, so a new score comes with a list of what changed.

**Writing the report.** The six-hourly report covers the time since the previous one and uses fixed rules with no language model, so it is cheap, gives the same answer twice and adds nothing of its own. It marks new scores and scored forum claims from earlier catch-ups as ACT (worth acting on) or ignore, and it always flags host posts and changes to datasets on a watch list. A new bundle earns ACT only if its first draw matches or beats the best mean among bundles drawn more than once, and a forum claim only if its score reaches that mean. The macOS scheduler, `launchd`, runs the whole job, and a weekly step refreshes the user list.

**Catching up with Claude.** `/catchup` is a Claude Code skill, a saved set of instructions for Claude. It collects again, writes Claude a digest of everything since the last session, and queues unread forum messages. Subagents running Haiku, a small Claude model, extract claims from the queue in batches of 40, four batches at a time. Each claim records a one-sentence summary, the technique, any score the author reports for their own work and a supporting quote of at most 20 words, and a validator rejects malformed results before they are stored. Claude then writes the briefing, starting from the report's ACT list and adding the forum claims. Among those, host rulings come first and competitors' claims are weighted by leaderboard position. A score that many teams share counts for less, because it has probably come from a public notebook submitted unchanged. The stored claims build up across sessions into a record of what competitors have said.

**Backtesting.** A replay mode runs the digest on a finished competition using only the standings that existed at each point. That tests the ranking and matching rules against a competition whose outcome is already known.

## Limitations

1. <span id="limitation-1"></span>The rate limit makes the first collect of a large competition take hours and later ones minutes, and it slows any other job using the same Kaggle account ([Method](#method)).
2. <span id="limitation-2"></span>The score endpoints are undocumented and could change without notice. Kintel keeps running when they do, but the report then loses its verified scores ([Method](#method)).
3. <span id="limitation-3"></span>The API lists at most 1,100 notebooks, so a full history needs Meta Kaggle, which only covers finished competitions. Name matching is also weak while a competition runs, so Kintel can only partly answer what the top teams said ([Method](#method)).
4. <span id="limitation-4"></span>Claim extraction records what people say, not whether it is true, and leaderboard position stands in for trust, though nothing checks that it is a good guide. Haiku also rarely fills the structured score fields, so many stated scores have to be read back out of the claim summaries ([Method](#method)).
5. <span id="limitation-5"></span>Pooling covers only the notebooks checked for scores and needs a `submission.zip` of 5 MiB or less, so competitions scored some other way get no noise level ([Method](#method)).
6. <span id="limitation-6"></span>Kintel does not collect the comments left under notebooks, or the write-ups that teams submit to Kaggle's hackathons.
7. <span id="limitation-7"></span>Nothing yet measures whether the report's ACT lines were right.

## Next Steps

The next stage is to measure the two parts that read and judge, the claim extraction and the ACT lines, since the collecting already runs unattended. Each limitation above has a matching step, and some sit with Kaggle and not with me.

1. The rate limit is Kaggle's and stays. The six-hourly job keeps the wait out of working sessions.
2. The endpoints are Kaggle's too, so the fallback is to report missing scores plainly when they break.
3. Notebook history and exact names for a running competition arrive only when it finishes and enters Meta Kaggle.
4. A hand-labelled sample of forum messages would measure claim extraction and show why the score fields come back empty. Cutting extraction down to the few messages that matter, without missing any of them, comes after.
5. Competitions scored without a submission file would need another measure of noise, and there is no design for one yet.
6. Comments and write-ups can be added to the collector once a briefing shows a gap they would fill.
7. Once a competition's final results are out, each ACT line can be scored against what turned out to matter.

## Technical Notes

Kintel is about 2,800 lines of Python with more than 70 unit tests, installed as an editable `uv` tool so `kintel` runs from any folder. One SQLite file holds the store, with the archived raw responses beside it. The weekly user list is more than 35 million rows, kept as Parquet and read through DuckDB.
