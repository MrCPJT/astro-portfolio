---
title: "Kintel: Keeping Up With a Kaggle Competition"
company: "Independent project"
startDate: "2026-09-25"
updated: "2026-12-30"
domain: "Data engineering and LLM agents"
summary: "A pipeline that follows a Kaggle competition's forum, notebooks, and leaderboard through the official API, and uses Claude to brief me on what changed."
outcome: "Catching up on a competition now means reading one report and one briefing in place of the whole forum."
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

A Kaggle competition runs for weeks, and most of what happens in it is written down in public. Competitors post results and tricks in the forum, the organisers (called hosts) answer questions about the rules, and public notebooks show working code with a leaderboard score attached. Reading all of it every day would take longer than competing does, and most of it is noise.

Kintel follows that material through Kaggle's official API and turns it into two things to read. A scheduled job writes a report from fixed rules every six hours, and Claude writes a briefing from the latest report and the new forum posts whenever I ask for one. Catching up now means reading one report and one briefing in place of the whole forum.

---

## Introduction

On Kaggle, teams train models for a shared task and are ranked on a public leaderboard while the competition runs. Around the leaderboard sit a forum and a library of public notebooks, and a popular competition produces hundreds of forum topics and over a thousand notebooks.

Three problems make a competition of that size hard to follow, the first of which is volume, since many of the notebooks are near-copies of a few originals. The second is that a notebook's score arrives a day or more after the notebook runs, so one look at a notebook is not enough. The third is that one score is a noisy measurement, because the same files can score differently each time they are submitted. One set ranged from 0.10 to 0.22 over 26 submissions, which means that a notebook with a higher score may only have been lucky, and that one good score reported in the forum says little on its own.

Kintel splits the work between code and language models. Code does the collecting, matching, and arithmetic, which need to be exact and repeatable, while the models read the forum posts and write the briefing, which fixed rules cannot do. What a model extracts from a post is stored, so no post has its claims extracted twice.

## Method

Kintel has two halves, a scheduled job and a `/catchup` session that I start myself. In the figure, a bundle is the set of files behind a submission, and lineage is the record of which notebooks were copied from which.

![Diagram of kintel in two lanes. Meta Kaggle is loaded into a SQLite store by hand, once a competition has finished. Every six hours, with no language model, the Kaggle API feeds the store, which feeds the bundles and then a rule-based report. In a /catchup session, Haiku subagents read forum posts from the store and send claims back, the store feeds notebook lineage and then a digest, and Claude writes the briefing from the digest and the report.](/figures/projects/kintel/pipeline-light.svg "Code gathers and checks the evidence. Language models read the forum posts and write the briefing.")

Each run of the job pulls new forum threads, notebooks, and the leaderboard through Kaggle's official API, starting from where the last run stopped. Kaggle limits how fast an account may call it, so the collector makes one call at a time from a single process and slows down whenever it is refused.

Meta Kaggle, the dataset that Kaggle publishes about its own site, covers only competitions that have finished. Once one closes, I run a command that filters the dataset to it with DuckDB and loads the result beside the live tables, adding exact user ids, every submission with its source notebook, and a leaderboard rebuilt for each day. While a competition is running it has nothing in Meta Kaggle, so Kintel works out where a forum poster ranks by matching forum names to leaderboard names, going through notebook authors, solo team names, and Meta Kaggle's list of accounts. A `check` command then reports how well the live tables and Meta Kaggle agree on a finished competition, so a bad join shows up as a number and not as a wrong briefing.

Scores come through the same API, whose search gives a notebook's best score and whose listing puts a competition's notebooks in order of score. Each time the job runs, Kintel looks up the top 100 notebooks, and where the search misses one, the order can still settle its score, since a notebook listed between two with the same score must have that score too. A best score does not say which version earned it, so a version is credited with that score only when the notebook has no other, which keeps the best of several attempts from passing for a typical one.

Kintel traces where a notebook came from by splitting its code into blocks of consecutive non-blank lines and giving each distinct block a hash, a short fingerprint of its text. Short blocks, and blocks found in more than a fifth of notebooks, are ignored, because imports and boilerplate say nothing about copying. A notebook's parent is then the earlier notebook that shares the most of its remaining code, as long as that is at least half, and following parents back leads from a hundred forks to the one original worth reading.

A scored notebook writes a `submission.zip`, the files that Kaggle scores, and Kintel reads it as long as it is no larger than 5 MiB, hashing the paths and contents of the files inside without running anything. Files submitted unchanged from different notebooks get the same hash, which lets their scores be pooled as repeat draws of one bundle. The spread of those draws gives the noise level of the leaderboard, and bundles are ranked by their mean draw and never by their best one. Each bundle also links to the most similar earlier bundle, so a new score comes with a list of what changed.

The macOS scheduler, `launchd`, starts the job every six hours, and its report covers the time since the previous one. The report is written from fixed rules with no language model, which makes it cheap and repeatable. New scores, and scored forum claims from earlier catch-ups, are marked either as worth acting on (ACT) or as ignorable, while host posts and changes to datasets on a watch list are always flagged. A new bundle earns an ACT only if its first draw matches or beats the best mean among bundles drawn more than once, and a forum claim only if its score reaches that mean.

The other half, `/catchup`, is a Claude Code skill (a saved set of instructions for Claude). It collects again, writes Claude a digest of everything since the last session, and queues the unread forum messages for subagents running Haiku, a small Claude model, which extract claims in batches of 40, four batches at a time. Each claim records a one-sentence summary, the technique, any score that the author reports for their own work, and a supporting quote of at most 20 words, and a validator rejects malformed results before they are stored. Claude then writes the briefing, starting from the report's ACT list and adding the forum claims, among which host rulings come first and competitors' claims are weighted by their position on the leaderboard. A score that many teams share counts for less, because it has probably come from a public notebook submitted unchanged.

A replay mode runs the digest on a finished competition using only the standings that existed at each point, which tests the ranking and matching rules against a competition whose outcome is already known.

## Limitations

The rate limit slows each run, along with any other job on the same Kaggle account, and the listing stops at 1,100 notebooks, which leaves the history of a large competition incomplete until it finishes and reaches Meta Kaggle. Names match poorly while a competition runs, so Kintel can only partly answer what the top teams said. Some notebooks are left without a score when neither the search nor the order settles them, which also leaves them out of the pooled draws. No noise level can be worked out for a competition whose notebooks write no `submission.zip`, or only ones larger than 5 MiB. Comments left under notebooks, and the write-ups that teams submit to Kaggle's hackathons, are not collected.

Claim extraction records what people say and not whether it is true, and leaderboard position stands in for trust although nothing checks that it is a good guide. Haiku also rarely fills the structured score fields, so many stated scores have to be read back out of the claim summaries. Nothing yet measures whether the report's ACT lines were right.

## Next Steps

The collecting already works, so what comes next is to measure the parts that read and judge. A hand-labelled sample of forum messages would show how good the claim extraction is and why the score fields come back empty, after which extraction could be cut down to the few messages that matter without missing any of them. Once a competition's final results are out, each ACT line can be scored against what turned out to matter. Comments and write-ups can be added to the collector when a briefing shows a gap that they would fill, but competitions scored without a submission file would need another measure of noise, and there is no design for one yet.

## Technical Notes

Kintel is about 3,200 lines of Python with more than 100 unit tests, installed as an editable `uv` tool so that `kintel` runs from any folder. It calls Kaggle only through the official `kaggle` package, keeps its store in one SQLite file, and reads Meta Kaggle through DuckDB. It is not affiliated with Kaggle or endorsed by it.
