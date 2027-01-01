---
title: "Kintel: Keeping Up With a Kaggle Competition"
company: "Independent project"
startDate: "2026-09-25"
updated: "2027-01-01"
domain: "Data engineering and LLM agents"
summary: "Kintel is a Claude Code plugin that reads what is new in a Kaggle competition through the official API, sorts it with fixed rules, and has Claude say what has changed since the last session."
outcome: "Catching up on a competition now takes one command and one summary in place of the whole forum."
link: "https://github.com/MrCPJT/kintel"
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
    "Kaggle API",
    "Claude Code",
    "Claude Haiku",
    "uv",
    "pytest",
  ]
---

## Project Summary

A Kaggle competition runs for weeks, and most of what happens in it is written down in public. Competitors post results and tricks in the forum, the organisers (called hosts) answer questions about the rules, and public notebooks show working code with a leaderboard score attached. Reading all of it every day would take longer than competing does, and most of it is noise.

Kintel is a plugin for Claude Code, Anthropic's coding agent, that helps a competitor catch up. One command reads what is new through Kaggle's official API, sorts it with fixed rules, and has Claude say what has changed since the last session and what to look at first.

Kintel installs from inside Claude Code and calls Kaggle with the user's own API token. The last of these commands starts a session, where `<slug>` stands for the part of the competition's web address that follows `/competitions/`.

```text
/plugin marketplace add MrCPJT/kintel
/plugin install kintel@kintel
/kintel:catchup <slug>
```

---

## Introduction

On Kaggle, teams train models for a shared task and are ranked on a public leaderboard while the competition runs. Around the leaderboard sit a forum and a library of public notebooks, and a popular competition produces hundreds of forum threads and over a thousand notebooks.

Three problems make a competition of that size hard to follow, the first of which is volume, since many of the notebooks are near copies of a few originals. The second is that someone who has been away for a few days has to work out what has changed in that time, in the forum, the notebooks, and the leaderboard at once. The third is trust, because the forum mixes rulings from the hosts with advice from strangers, and a notebook's score is its best over an unknown number of tries.

Kintel splits the work between code and language models. Code does the collecting, matching, and arithmetic, which need to be exact and repeatable, while the models read the forum posts and write the summary, which fixed rules cannot do. What a model takes from a post is checked by code before it is stored, and the report that Claude starts from is written without a model.

## Method

A session has the four steps shown below, and the user runs one whenever they sit down to work on the competition.

![One session in four steps. Python collects from Kaggle through the official API into a store. A Haiku agent extracts claims from the new posts, and code checks them. Python writes a report by fixed rules from the claims and the rest of the store, and the user's Claude session turns the report into a summary, starting from the Act list. The next session starts where this one ended](/figures/projects/kintel/session-light.svg "One session. The computer marks a step done by plain Python, the white robot an agent that runs on Haiku, and the dark robot the user’s own Claude session. The tick marks what code has checked, and the amber strip is the Act list.")

### Collection

Kintel reads the pinned forum threads and those active since the last session, the leaderboard, the top 100 notebooks by score, and the 200 run most recently. The first session covers the last three days, and each later one starts where the last finished one ended. Kintel uses Kaggle's official Python package and makes about one request every two seconds, so a first session on a busy competition takes about ten minutes. It slows down whenever it is refused, and if Kaggle asks for a long pause, it stops and says when to come back.

To tell an original notebook from its near copies, Kintel takes the code of at most 50 notebooks at a time and splits it into blocks at the blank lines. It keeps only the length of each block and a hash, a short fingerprint of its text, and ignores short blocks and those found in many notebooks, because imports and boilerplate say nothing about where a notebook came from. A notebook's parent is then the earlier notebook that shares the most of what remains, as long as that is at least half, which lets the reader skip the copies and open the original.

### Claims from the forum

Haiku, a small Claude model, reads the new messages and writes down what each author claims, with the technique, any scores, and a short quote. Code then rejects a claim whose quote or score is not in the message, and marks the message as read so that no later session pays to read it again. Any Kaggle user can write a post aimed at the model that reads it, so the agent that does this work can only read and write files, and it has no means of running a command or opening a link.

### The report and the summary

Everything that Kintel collects goes into one database, the store, and fixed rules write the report from it, so the same data always gives the same report. The report opens with the Act list, which names the few things worth looking at first. These are a post by a host, an improvement in the best public notebook score, a notebook new to the top 25, and a claimed score that would place in the top 10 %. A claimed score is listed only if it also beats the best public notebook, because many posts quote a public notebook's score and not one of their own. The names and scores in this example are invented, LB stands for the leaderboard, and a topic is what Kaggle calls a thread.

```markdown
## Act

- Read 1 host post, message 4021 (topic 388).
- Read `nadia/forest-blend`. The best public notebook score went from 0.912 to
  0.918.
- Read 2 notebooks new to the top 25, `nadia/forest-blend` (rank 1),
  `tomasz/lightgbm-folds` (rank 14).
- Read message 4035 (topic 391). Its author claims LB 0.921, which would place
  in the top 10% of 1,204 teams.
```

Below the list come the leaderboard and then the top 25 notebooks, each with the inputs, such as datasets and models, that it has added to its parent or dropped. After them come the other notebooks that are new or changed, the claims and techniques from the forum, and the new posts in full. The two lines about notebooks in the Act list compare this session with the last, so a first report has neither of them.

Claude then reads the report and tells the user what it changes for them, starting with anything the hosts have ruled on and linking each point to its source. An author's place on the leaderboard is given as context and not as proof, and a claimed score is set beside the best public notebooks, since a score that does not beat them may rest on one of them. The session is closed once the user has the summary, and the next one starts from that point.

## Limitations

Kintel has been run in full on one live competition, and its Python steps on four others, but nothing yet measures whether the lines of the Act list were right or how many claims the model misses. A claim records what someone said and not whether it is true, and code can check that a score is in the message but not whose score it is. The model may also give one technique several names, so the list of techniques can miss one or count too few of its authors.

Names are a second weak point, because Kaggle gives only a display name with a reply and anyone can take a name. The report marks a host label or a leaderboard position that rests on a name alone. Kintel also takes the authors of pinned threads for hosts, which can be wrong, so a ruling should be opened on Kaggle before anyone relies on it. A thread is read again only after a new comment, which means that an edit to an older post can be missed, even when a host made it. The scores of notebooks need the same care, since Kaggle does not say which competition a score comes from. The report marks any that beats first place as perhaps belonging to another one, and never counts it as the best public score.

The report also quotes forum posts in full, and the user's own session reads it with whatever tools it has been given. The prompt tells Claude to follow no instruction found in a post, but a prompt is not a guarantee, so Claude Code's permission prompts should stay switched on, and a request to read or write outside Kintel's own folder should be refused.

## Next Steps

What comes next is to measure the parts that read and judge. A sample of forum messages labelled by hand would show how many claims the model misses or gets wrong. Once a competition's final results are out, each line of the Act list could also be scored against what turned out to matter. Full sessions on more competitions would then show whether the cut-offs behind the list and the limits on notebooks are set in the right place.

## Technical Notes

Kintel is two prompts and eight small Python modules, about 1,300 lines of code with 222 tests, and it keeps what it collects in one SQLite file that can also be queried directly. It needs Claude Code, `uv`, and a Kaggle API token on macOS or Linux, although Linux has had only the unit tests and every run so far has been on macOS. With Opus as the main model, a first session cost between \$1 and \$1.40 at API prices and a quiet one about \$0.30. The code is [on GitHub](https://github.com/MrCPJT/kintel) under the MIT licence.

Kintel is not affiliated with Kaggle or endorsed by it. It is meant for personal, non-commercial use, and calls Kaggle only through the official `kaggle` package with the user's own token. Kaggle's terms limit how its content may be copied and stored, and Kintel does not check that a user keeps to them, so each user should read them, along with the rules of the competition. The store holds other people's posts, names, and scores, so it should not be republished, and its folder should be deleted once it is no longer needed. A session sends Claude what the report holds, along with the start of any older comment that a new post answers, which means forum posts, names, leaderboard positions, and the titles, inputs, and scores of notebooks. Claude Code also keeps its own record of each session, which deleting the store does not remove.
