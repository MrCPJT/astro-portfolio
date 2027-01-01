---
title: "Mina: Literature Reviews With Checked Citations"
company: "Independent research"
startDate: "2026-10-16"
updated: "2027-01-01"
domain: "LLM agents and evaluation"
pinned: true
summary: "Mina is a Claude Code plugin that takes a question through search, screening, reading, and writing, while plain code checks the quotes and numbers, builds the citations, and writes the review out only when every check passes."
outcome: "In its latest test run, Mina screened 1,004 papers, read 12 of them, and wrote a checked review in 35 minutes."
link: "https://github.com/MrCPJT/mina"
thumbnail: "/sprites/projects/literature-review-pipeline.png"
hero:
  src: "/figures/projects/literature-review-pipeline/hero.webp"
  still: "/figures/projects/literature-review-pipeline/hero.png"
  alt: "By lamplight, a fox reads an open book while one robot brings a stack of papers and another checks a page with a magnifying glass."
  width: 368
  height: 88
technologies: ["Python", "Claude Code", "SQLite", "OpenAlex", "GitHub Actions"]
---

## Project Summary

An AI agent can write a fluent literature review in minutes, but nothing in the text shows whether its references exist, whether they support the sentences beside them, or how many papers the search missed.

Mina is a plugin for Claude Code, Anthropic's coding agent, that runs the whole review, from the first search to the finished text. Claude does the searching, reading, and writing, while plain code holds the text to its sources. The code looks for each quote in its paper and for each number in a quote, builds the citations itself, and writes the review out only when every check passes.

Mina installs from inside Claude Code, and the last of these three commands starts a review in a folder named `city-bees`.

```text
/plugin marketplace add MrCPJT/mina
/plugin install mina@mina
/mina:lit-review city-bees
```

---

## Introduction

A literature review answers a question from what has already been published, which means finding the papers that bear on it, deciding how far to trust each one, and setting out what they say together. Done to the standard of a systematic review, the strictest kind and the one that clinical guidelines rest on, the work takes an average of 67.3 weeks from registration to publication [[1]](#ref-1). Large language models can now carry out each of those steps in minutes. PaperQA2 matches or exceeds experts at finding facts in papers, summarising a topic, and spotting contradictions [[2]](#ref-2), and AgentSLR automates the stages of an epidemiological review and scores each one against the work of experts [[3]](#ref-3).

The difficulty lies in knowing when to trust the result, because a model writes a wrong sentence as fluently as a right one. The first fault to draw notice was the invented reference, and when Walters and Wilder (2023) asked ChatGPT for short reviews, 55 % of the citations from GPT-3.5 and 18 % of those from GPT-4 turned out to be made up [[4]](#ref-4). A system that searches before it writes can avoid inventing papers by citing only what it has found, yet a real citation can still sit beside a sentence that it does not support. Liu et al. (2023) had people audit four search engines that write their own answers, and found that only 51.5 % of the sentences were fully supported by the citations beside them [[5]](#ref-5).

The last fault leaves no trace in the text at all. A review is judged by what it leaves out, since a missed study can tilt its conclusion, but a review built on a third of the papers that matter reads much like one built on all of them. Mina was designed around these three faults, the invented reference, the unsupported sentence, and the missing paper. The first two can be checked against the papers themselves, by code where a rule can settle the matter and by a second agent where it takes reading. The third cannot be settled that way, so each review measures its own search as far as it can and prints the result.

## Method

### A round of the review

A review starts from a brief, a short file that Mina fills in with the user, which holds the question, the criteria for keeping a paper, the first search queries, and the limits on how much to read. Mina works from the brief in rounds, and each round takes the nine steps shown below.

![One round of a review in nine steps. Agents search with the brief's queries and screen abstracts, code follows citations from the papers kept to new candidates, and agents read the kept papers into claims. A triage agent picks what to keep, the main session writes a draft from the claims, and three agents verify its sentences, challenge its gaps, and reread whole papers. The gaps still open start the next round](/figures/projects/literature-review-pipeline/round-light.svg "One round of a review. White robots are agents with one task each, the dark robot is the main Claude session, and the computer is plain code. A tick marks what code has checked, and the amber strip holds the gaps that the review has found.")

Two or three agents, each a separate Claude session with one task, search arXiv, any websites named in the brief, and OpenAlex, an open index of research papers. Mina searches OpenAlex by meaning and not by keyword, so a paper can turn up under words that the query never used. Other agents screen what comes back on its title and abstract, and one that is unsure of a paper marks it as unclear and does not exclude it, because a wrong exclusion loses a paper for good.

Studies of one topic tend to cite each other, so the third step looks for the papers that no query reached, and it needs no agent. Using the records in OpenAlex, plain code follows the citations of every paper that was kept or marked unclear, back to the papers it cites and, unless more than 300 papers cite it, forward to those that do. One pass brings back up to 300 new papers, the ones with the most links to those already followed, and they are screened like the rest before the next pass begins. A round makes up to three passes by default, and fewer when one of them adds little.

Mina then takes the papers that scored highest in the screening, up to the limit in the brief, and one agent reads each of them, in full where an open copy exists, and records what the paper claims. A claim is a single statement with a word-for-word quote behind it, along with the place in the paper where the quote stands and the setting in which the result holds. A triage agent drops the papers that add little and flags the claims that contradict each other, after which the main Claude session writes the draft from the claims that are left.

The draft also names the gaps it has found, meaning the questions that its papers leave open, and gives each one a set of queries for the next round to search. Mina stops when it reaches the limit on rounds, when no gap has queries left, or when a round adds too few papers to be worth another. Every step leaves its files on disk, so a review that is interrupted resumes from the last step it finished.

### The checks in code

The claim is what makes a sentence checkable, because it ties the sentence to words that can be looked up. The next figure follows one claim from a test review, which asked whether collar devices stop pet cats from catching wildlife, and the paper behind it is a Swiss trial by Geiger et al. (2022) [[6]](#ref-6).

![A figure of 37 % followed from a paper to a review. Code finds the quote in the paper and the number in the quote, then the number of the drafted sentence in the claim's quote, while an agent rules that the quote supports the sentence. Code replaces the claim's ID with Geiger et al. 2022, and an agent then reads the whole paper beside the review](/figures/projects/literature-review-pipeline/claim-light.svg "One number on its way from a paper into a review. The computer marks a check made by code, and the robot a check made by an agent that did not write the text.")

When Mina reads a paper it saves the text, and code accepts a claim only if the quote is in that text and every number in the claim is in the quote. The writer cites the claim by its ID and never types a reference, because code looks the ID up, prints the authors and year, and builds the reference list. Code also refuses a claim that takes a number from an abstract alone, and looks up each cited paper in case it has been retracted.

Code then goes through the draft, and it writes the review out only when nothing fails. An unknown ID is a failure, as is any sign of a reference typed by hand, which means a link, a DOI, an "et al.", or a year in brackets. Each number must be in one of the claims cited beside it, and each quotation of four words or more must be in the text of a paper cited there.

Whether the quote bears out the sentence is a matter of reading, so a separate agent rules on that, shown only the sentence and its passages, and a single ruling against a sentence also stops the review. Sentences that draw several studies together are the exception, because no single passage can support them, so Mina marks them as inferences and lists them for the user with the agent's verdicts.

### The second reading

A sentence can match its passage and still mislead, because a paper may qualify a result several pages after stating it. Once a review has passed the checks, one agent for each cited paper reads that paper in full beside it and reports what the review gets wrong or leaves out. Mina adds whatever claims are missing, mends the text, and runs the checks again, then tells the user of any paper that was not read a second time and of any fault that it left. The passage below comes from a test review on city beekeeping and describes a study of Montreal's bees by MacInnis et al. (2023) [[7]](#ref-7), in which richness means the number of species.

> In Montreal, wild bee species richness fell with honey bee abundance across urban greenspaces (MacInnis et al. 2023). […] Total wild bee abundance did not respond (MacInnis et al. 2023). When native species were analysed on their own, honey bee abundance had no detected influence on their richness or abundance (MacInnis et al. 2023). […] The authors add that such negative correlations are not direct evidence of competitive exclusion (MacInnis et al. 2023).

The last two sentences were missing from the first draft and were added after an agent had read the whole paper. Without them, the opening finding would read as firmer than its authors take it to be.

### Missing papers

No check on the text can show that a paper is missing, so each review carries up to three measures of its own search. Before the first search, Mina sets aside a recent survey of the topic, keeps it from the agents that search, and afterwards counts how many of its relevant references they found. The share comes with a 95 % confidence interval, because often only a handful of references qualify. A larger model screens a sample of the excluded papers again without seeing the first decision, which gives the rate at which the two disagree. An agent also takes each gap that the draft claims and searches for work that fills it, since a gap in a review may be only a gap in its search. The results are printed in the review, and where no survey fits the question, Mina tells the user that the first of the three is missing.

## Results

Mina has had seven full test runs on three questions, all of them on macOS, and the table lists them in order. The plugin changed along the way, so the rows follow its development and are not a like-for-like comparison.

| Question                                       | Papers screened | Papers read | Held-out papers found |
| ---------------------------------------------- | --------------: | ----------: | --------------------: |
| City beekeeping and wild bees, over two rounds |             599 |          20 |                1 of 1 |
| The same question, in one round                |             302 |          14 |                4 of 4 |
| Background music and reading comprehension     |             123 |          10 |                3 of 8 |
| Collar devices and what pet cats catch         |              71 |          10 |                7 of 7 |
| Collar devices, with citations followed        |             115 |          11 |          not measured |
| Collar devices again                           |             127 |          10 |                6 of 6 |
| City beekeeping, with three citation passes    |           1,004 |          12 |                1 of 1 |

The last column counts how many of the relevant references in the survey set aside beforehand were found, and in the fifth run no survey was set aside. With so few to look for, it gives only a rough idea of coverage, although the review of music and reading shows how much a single round can miss.

One round of Mina's search found a median of 57 % of the studies that the authors of 16 published reviews had included, or 61 % with Semantic Scholar, a second index, added to the search. It found under half of them for about a third of the reviews, and all of these shares are estimates, because they come from a replay of the search in which most of the screening decisions were simulated.

The runs of one round took between 28 and 51 minutes, and the run of two rounds took 55. The first three times leave out the second reading, which was added later and takes a further 5 to 20 minutes. The latest, at 35 minutes, covers only part of it, because a spending limit set for that test left Mina to read five of its twelve papers again.

After the second reading, Claude agents audited 717 sentences from six of the reviews against the papers and judged that 663 of them held, or 92 %. Of the rest, 43 left something out and 11 were wrong, none of them seriously. The share was between 92 % and 97 % in five of the reviews and lowest in the latest, at 86 %, where seven of the 16 faulty sentences rest on papers that Mina had not read again. Each of these shares is best read as an upper limit, because a model that judges another model's writing can pass a fault that a person would catch, and no person has audited a review yet.

## Limitations

The code matches patterns, so it catches the usual slips but can miss an odd one, such as a wrong sign or unit, and whether a quote supports its sentence remains a model's judgement. Mina also has only the text of its papers to go on, so it cannot tell when a study has made up its results, and a conclusion that rests on a single study deserves a closer look.

Mina also misses papers, about four in ten of them for the median review in the replay above, and the brief limits how many of those it does find are read. More passes along the citations find more, at up to 300 extra papers to screen for each, but Mina remains better suited to a first map of a subject than to a review that has to be complete. Only open copies are read, and where a publisher refuses the download, Mina falls back on the abstract and names the paper, so that the user can supply a file.

Papers and web pages are text that anyone can write, and some may carry instructions aimed at the model that reads them. In 32 trials of single agents none followed an instruction hidden in a paper, but a cleverer attack might succeed. The agents that read the papers and check the review cannot run commands, but the main session and the agents that search can, so Claude Code's permission prompts should stay switched on. The other platforms also need testing, because Linux has had only the unit tests and Windows has had none.

## Next Steps

The first need is for a person to audit a finished review sentence by sentence, because every judgement of the text so far has come from a model. An earlier version of Mina was scored on its screening and reading against the decisions of epidemiologists, but its prompts have since changed, so those tests must be run again before their results can be claimed for this one. The three passes along the citations have been tried in only one full review, and more runs would show how much of what they find reaches the finished text.

## Technical Notes

Mina is nine prompts, five Python scripts, and one hook, a command that Claude Code runs each time an agent records a paper, so that a quote or number that fails its check is caught at once. The scripts come to about 2,000 lines and use only the standard library. Mina needs Claude Code, Python 3.9 or later, and `pdftotext`, which turns a PDF into text, and it runs on macOS and Linux. Haiku, a small Claude model, does the searching and screening, while the larger Sonnet does the reading and checking. The writing is left to whichever model the user's own session runs, which was Opus in the tests.

No API key is required, although a free one for OpenAlex is worth having, because publishers refuse many downloads and the key gives access to the copies that OpenAlex keeps. In one test run without a key, five papers could be read only as abstracts, and the key would have opened three of them. A key for Semantic Scholar adds that index to the search.

A review has cost up to about \$2 for each paper read, at API prices, and Mina gives an estimate before it reads any. For a first review the README suggests one round of ten papers, which takes about an hour and costs up to about \$20.

Most changes to Mina are a line of text, since the question and its limits sit in the brief and what each agent does sits in its prompt. The checks are in two of the scripts, and 172 unit tests cover all five scripts along with the commands in the prompts. The code is [on GitHub](https://github.com/MrCPJT/mina) under the MIT licence.

## References

1. <span id="ref-1"></span>Borah, R., Brown, A. W., Capers, P. L. and Kaiser, K. A. (2017). Analysis of the time and workers needed to conduct systematic reviews of medical interventions using data from the PROSPERO registry. _BMJ Open_, 7(2), e012545. [doi:10.1136/bmjopen-2016-012545](https://doi.org/10.1136/bmjopen-2016-012545)
2. <span id="ref-2"></span>Skarlinski, M. D. et al. (2024). Language agents achieve superhuman synthesis of scientific knowledge. [arXiv:2409.13740](https://arxiv.org/abs/2409.13740)
3. <span id="ref-3"></span>Padarha, S. et al. (2026). Evaluating AI-based scientific knowledge synthesis with epidemiological systematic reviews. [arXiv:2603.22327](https://arxiv.org/abs/2603.22327)
4. <span id="ref-4"></span>Walters, W. H. and Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. _Scientific Reports_, 13, 14045. [doi:10.1038/s41598-023-41032-5](https://doi.org/10.1038/s41598-023-41032-5)
5. <span id="ref-5"></span>Liu, N. F., Zhang, T. and Liang, P. (2023). Evaluating verifiability in generative search engines. _Findings of the Association for Computational Linguistics: EMNLP 2023_, 7001–7025. [doi:10.18653/v1/2023.findings-emnlp.467](https://doi.org/10.18653/v1/2023.findings-emnlp.467)
6. <span id="ref-6"></span>Geiger, M., Kistler, C., Mattmann, P., Jenni, L., Hegglin, D. and Bontadina, F. (2022). Colorful collar-covers and bells reduce wildlife predation by domestic cats in a continental European setting. _Frontiers in Ecology and Evolution_, 10, 850442. [doi:10.3389/fevo.2022.850442](https://doi.org/10.3389/fevo.2022.850442)
7. <span id="ref-7"></span>MacInnis, G., Normandin, E. and Ziter, C. D. (2023). Decline in wild bee species richness associated with honey bee (_Apis mellifera_ L.) abundance in an urban ecosystem. _PeerJ_, 11, e14699. [doi:10.7717/peerj.14699](https://doi.org/10.7717/peerj.14699)
