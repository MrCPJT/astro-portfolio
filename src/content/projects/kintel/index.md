---
title: "Kintel: Keeping Up With a Kaggle Competition"
company: "Independent project"
startDate: "2026-09-25"
domain: "Data engineering and LLM agents"
summary: "A pipeline that collects a Kaggle competition's forum, notebooks and leaderboard into SQLite every six hours, verifies notebook scores, groups submissions by content to measure leaderboard noise, and hands Claude a rule-based report to start each catch-up from."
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

A Kaggle competition runs for weeks, and most of what happens in it is written down in public. Competitors post results and tricks in the forum, hosts answer questions about the rules, and public notebooks show working code with a leaderboard score attached. Reading all of it every day takes longer than competing, and most of it is noise.

Kintel collects that material into one database and turns it into two things to read. A scheduled job writes a report from fixed rules every six hours, and a Claude Code command turns the latest report and the new forum posts into a briefing. It runs unattended on every competition I track, and a catch-up became one report and one briefing to read instead of the whole forum.

---

## Introduction

**Kaggle competitions.** On Kaggle, teams train models for a shared task and are ranked on a public leaderboard while the competition runs. Around the leaderboard sits a forum and a library of public notebooks, and a popular competition produces hundreds of forum topics and over a thousand notebooks.

**Why keeping up is hard.** Volume is the first problem, since many of those notebooks are near-copies of a few originals. Scores are the second. A notebook's public score arrives a day or more after it runs and Kaggle's documented API never returns it, and an early attempt to guess scores from leaderboard timing labelled a notebook that scored 0.22 as unscored for three days. The third is noise. A single leaderboard submission is one random draw, so a notebook that scores higher once may only have been lucky, and a forum post that reports one good score says little on its own.

**What Kintel does differently.** Kintel splits the work by what each part is good at. Code does the collecting, matching and arithmetic, because those need to be exact and repeatable. A language model only reads forum prose, which fixed rules cannot do, and its output is stored so no message is read twice.

## Method

![Diagram of kintel in two lanes. Every six hours, with no language model, the Kaggle API, notebook pages and Meta Kaggle feed a SQLite store, which feeds lineage and bundle tables and then a rule-based report. In a /catchup session, a briefing feeds Haiku subagents that send claims back to the store, and Claude writes the synthesis from the report.](/figures/projects/kintel/pipeline-light.svg "Code gathers and checks the evidence; a language model only reads forum posts.")

**Collecting.** Each run pulls new forum threads, notebooks and the leaderboard through the Kaggle API, starting from the last fetch. Every raw response is saved to disk before it is parsed, so the database can be rebuilt without fetching again. Kaggle rate-limits the whole account, so the collector makes one call at a time from a single process.

**Joining to Meta Kaggle.** Meta Kaggle is Kaggle's public dump of its own data, and DuckDB filters it to one competition and loads it beside the live tables. For a finished competition this gives exact user ids, every submission with its source notebook, and a leaderboard rebuilt for each day. A running competition has nothing in Meta Kaggle yet, so Kintel matches forum names to leaderboard names through notebook authors, solo team names and a weekly copy of Kaggle's user list. A `check` command reports how well the two sources agree, so a bad join shows up as a number and not as a wrong briefing.

**Checking notebook scores.** Scores come from the two undocumented endpoints behind Kaggle's notebook pages, which work without signing in once a request to the home page sets a cookie. Each notebook run is asked for its score once, and again while it is under four days old and still unscored, which catches late scores without polling old runs forever.

**Tracing notebook families.** Each notebook's code is split into blocks of consecutive non-blank lines, and each block is stored once by hash. Short blocks and blocks found in more than a fifth of notebooks are ignored, because imports and boilerplate say nothing about where a notebook came from. A notebook's parent is the earliest notebook that shares at least half of its remaining code, so a hundred forks collapse onto the one original worth reading.

**Pooling repeat submissions.** For every submitted run, Kintel downloads its `submission.zip` and hashes the file paths and contents, without unpacking or running anything. The same files submitted from different notebooks get the same hash, so their scores pool into repeat draws of one bundle. The spread of those draws gives the leaderboard's noise level, and bundles are ranked by their mean draw, never their best one. Each bundle also links to the most similar earlier bundle, so a new score comes with the change that produced it.

**Writing the report.** The six-hourly report covers the time since the previous one and uses fixed rules with no language model, so it is cheap, gives the same answer twice and cannot invent anything. It marks new scores, host posts, changes to watched datasets and scored forum claims as ACT or ignore. A new bundle earns ACT only if its first draw beats the best repeated mean, and a forum claim only if its score reaches that mean. A macOS launch agent runs the whole job, and a weekly step refreshes the user list.

**Catching up with Claude.** `/catchup` is a Claude Code skill that collects, writes a briefing of everything since the last session, and queues unread forum messages. Haiku subagents extract claims from the queue in batches of 40, four at a time. Each claim records its kind, the technique, any score the author reports for their own work and a supporting quote of at most 20 words, and a validator rejects malformed results before they are stored. Claude then writes the synthesis, starting from the report's ACT list. Host rulings come first, competitors' claims are weighted by leaderboard position, and people whose score matches a public notebook count for less. The stored claims build up across sessions into a record of what competitors have said.

**Backtesting.** A replay mode runs the report on a finished competition using only the standings that existed at each point. That tests the ranking and matching rules against a competition whose outcome is already known.

## Limitations

1. <span id="limitation-1"></span>The rate limit makes a full collect of a busy competition take minutes, and it slows any other job using the same Kaggle account ([Method](#method)).
2. <span id="limitation-2"></span>The score endpoints are undocumented and could change without notice. Kintel fails soft when they do, but the report then loses its verified scores ([Method](#method)).
3. <span id="limitation-3"></span>A full notebook history needs Meta Kaggle, which only covers finished competitions, because the API's notebook list stops at 1,100. Name matching is also weak while a competition runs, so "what did the top teams say" has only a partial answer ([Method](#method)).
4. <span id="limitation-4"></span>Claim extraction records what people say, not whether it is true, and leaderboard position stands in for trust without checking it. Haiku also rarely fills the structured score fields, so most stated scores have to be read back out of the claim summaries ([Method](#method)).
5. <span id="limitation-5"></span>Pooling depends on a run producing a `submission.zip`, so competitions scored some other way get no noise level ([Method](#method)).
6. <span id="limitation-6"></span>Kintel does not collect notebook comments or hackathon write-ups.
7. <span id="limitation-7"></span>Nothing yet measures whether the report's ACT lines were right.

## Next Steps

The next stage is to measure the two parts that read and judge, the claim extraction and the ACT lines, since the collecting already runs unattended. Each limitation above has a matching step, and some sit with Kaggle and not with me.

1. The rate limit is Kaggle's and stays. The six-hourly job keeps the wait out of working sessions.
2. The endpoints are Kaggle's too, so the fallback is to report missing scores plainly when they break.
3. Notebook history and exact names for a running competition arrive only when it finishes and enters Meta Kaggle.
4. A hand-labelled sample of forum messages would measure claim extraction and show why the score fields come back empty. Narrowing extraction to the messages that matter, without missing the few that do, comes after.
5. Competitions scored without a submission file would need another measure of noise, and there is no design for one yet.
6. Comments and write-ups can be added to the collector once a briefing shows a gap they would fill.
7. Once a competition's final results are out, each ACT line can be scored against what turned out to matter.

## Technical Notes

Kintel is about 2,650 lines of Python with 21 unit tests, installed as an editable `uv` tool so `kintel` runs from any folder. One SQLite file holds the store, and the archived raw responses beside it are the source of truth. The weekly user list is about 34 million rows, kept as Parquet and read through DuckDB.
