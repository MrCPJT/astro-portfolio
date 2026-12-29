---
title: "Mina: An End-to-End Agentic SLR Pipeline"
company: "Independent research"
startDate: "2026-10-16"
updated: "2026-12-28"
domain: "LLM agents and evaluation"
pinned: true
summary: "Mina is a pipeline of Claude agents that writes systematic reviews in rounds, from search to checked draft, and measures how well each stage does."
thumbnail: "/sprites/projects/literature-review-pipeline.png"
hero:
  src: "/figures/projects/literature-review-pipeline/hero.webp"
  still: "/figures/projects/literature-review-pipeline/hero.png"
  alt: "By lamplight, a fox reads an open book while one robot brings a stack of papers and another checks a page with a magnifying glass."
  width: 368
  height: 88
technologies: ["Python", "Claude Code", "SQLite", "GitHub Actions"]
---

## Project Summary

Ask an AI agent for a literature review and you get one in minutes, fluent and fully cited. What you can't see is what it missed. The review reads just as well whether the search found every key paper or a third of them.

Mina is a pipeline of Claude agents that writes systematic reviews in rounds, and it scores each stage, against expert decisions where they exist, so that the gaps show up as numbers. Its screener matches the best published model on 16,242 abstracts labelled by epidemiologists, for $5.67 in total. Tracing where key papers were lost showed that most go missing after screening, which changed what I worked on next.

---

## Introduction

**Systematic reviews.** A systematic review answers a research question from all the evidence on it, not a sample. Reviewers search several databases, screen thousands of titles and abstracts against fixed criteria, read the studies that pass and pool what they report. Clinical guidelines and public health policy are built on these reviews.

**Slow, and blind to gaps.** The work is slow, and the average review takes 67.3 weeks from registration to publication [[1]](#ref-1). But speed is only half the problem, because a review is judged by what it leaves out. A missed study can tilt a pooled result, and nothing in the finished text shows that it is missing.

**Automation so far.** Active-learning tools such as ASReview rank abstracts so a reviewer reads the likely includes first [[2]](#ref-2), but a person still reads them and decides when to stop. Large language models can screen on their own. GPT-4 roughly matched human screeners on some datasets, yet its agreement fell to between none and moderate once chance and class imbalance were taken into account [[3]](#ref-3). Writing is weaker still, and in short reviews written by ChatGPT, 55 % of GPT-3.5's citations and 18 % of GPT-4's were made up [[4]](#ref-4). Agents built on retrieval, such as PaperQA2, ground their answers in real papers and match experts on summary tasks [[5]](#ref-5). AgentSLR goes furthest, running the whole review with agents and scoring it against reviews curated by epidemiologists [[6]](#ref-6).

**Where Mina fits.** These systems are scored on the papers they keep or on the text they write. None of them follows the papers that matter through each stage to see where they are lost. Mina is a review pipeline built around that measurement. Each stage has its own score, every change must clear a rule written before its first run, and each round estimates how many relevant papers it has still not found.

## Method

Mina works in rounds. Each round searches Semantic Scholar, OpenAlex, arXiv and the web, screens the abstracts against a written rubric and follows citations out from the strongest papers. It reads the full text of the papers that pass, up to a set number a round, picks which of those the draft may use (triage) and writes the draft. A claim reaches the draft only if its quote appears in the paper and a verifier agent finds that the quote supports it, at least in part. The gaps the draft cannot fill become the next round's queries.

Running the loop is the easy part. Measuring it is harder, because each stage needs something to be scored against.

![The four stages on a line. Search is scored against key papers from held-out surveys, screening against 16,242 abstracts labelled by experts, reading against AgentSLR extraction labels, and writing against quote checks and a verifier agent](/figures/projects/literature-review-pipeline/measures-light.svg "What each stage is scored against.")

For screening the answer is known. AgentSLR's epidemiologists made an include or exclude call on each of 16,242 abstracts across seven pathogens [[6]](#ref-6), so the screener can be scored as a classifier against their calls. The same release holds the experts' extraction sheets, so reading is scored the same way. Search and the finished review have no labels like these. They are scored against key papers, the studies that a published survey on the same question cites and that a Sonnet screener also passes against the review's rubric. The survey is held out, meaning the pipeline is told not to build on it. That separation is imperfect, as [Where the key papers go](#where-the-key-papers-go) explains.

Model output varies from run to run. Ten passes of one screener prompt over the same 300 abstracts differed by up to 7 percentage points, which is enough to hide most of the changes worth testing or to fake one. So each change runs several times, is reported with an interval, and is judged against a rule fixed before its first run.

Key papers exist for a benchmark but not for a live review on a new question, and a live round still needs some idea of how much it has missed. Ecologists count the fish in a pond by catching some, marking them, throwing them back and catching again. If half the second catch carries marks, the first catch was probably about half the pond. Kastner and colleagues showed the same trick works on review searches [[7]](#ref-7).

<figure class="project-figure project-illustration pixel-scene" data-scene="capture-recapture">
  <div class="scene-stage">
    <canvas role="img" aria-label="A fox and a cat each net some of the fish in a pond. The fish caught by both give an estimate of how many fish the pond holds."></canvas>
  </div>
  <div class="scene-readout">
    <div class="scene-fox" data-show="fox" tabindex="0">Fox's catch, n<sub>1</sub><b data-n1>0</b></div>
    <div class="scene-cat" data-show="cat" tabindex="0">Cat's catch, n<sub>2</sub><b data-n2>0</b></div>
    <div data-show="both" tabindex="0">Caught by both, m<b data-m>0</b></div>
    <div>Estimated total, N̂<b data-est>–</b></div>
  </div>
  <figcaption>The fox and the cat each net the pond once. The fox's catch turns orange and the cat's turns yellow, and a fish caught by both is orange in front and yellow behind. Equation 1 turns the three counts into N̂, an estimate of the 24 fish the pond holds.</figcaption>
</figure>

Mina treats search and citation-following as the two catches. If search finds $n_1$ included papers, citations find $n_2$ and $m$ turn up in both, the pond holds about $n_1 n_2 / m$. Chapman's version of that ratio stays finite when the overlap is small [[8]](#ref-8):

$$
\hat{N} = \frac{(n_1 + 1)(n_2 + 1)}{m + 1} - 1.
\tag{1}
$$

The estimate assumes the two catches are independent. Here they are not, since citations start from papers search found, so $\hat{N}$ is a rough guide rather than a count (Appendix B).

## Results

### Where the key papers go

Four finished reviews were scored against 67 key papers from held-out sources (three surveys and one single paper), and only 10 were cited. Search never found 18 and screening removed 3. The largest loss came after screening, where 27 papers passed and were never read, and triage then dropped 9 more.

These figures flatter the pipeline in places. Six of the 67 were seed papers named in a review's brief, including 3 of the 10 cited, so without them the reviews cited 7 of 61. One review had also read its survey before the survey was held out. The pipeline prints the titles of missed key papers too, which can steer the searches of later rounds, and two of the four reviews ran more than one round.

![Key papers left after each stage of the pipeline, across four finished reviews: 67 key papers, 49 found by search, 46 passed screening, 19 read and 10 cited](/figures/projects/literature-review-pipeline/key-flow-light.svg "Totals across four finished reviews. Dashed outlines mark what each stage lost.")

Reading more does not fix this on its own. For one review I marked 17 findings from its held-out survey that the review ought to state. Reading 30 more of the papers that passed screening added 1.33 of them on average, against a bar of 3 set beforehand.

### Search

To compare search designs I borrowed the screening labels and counted how many of the papers the experts included (expert includes) each one found. The stock search, eight plain queries, found 9 %. Rewriting each query three ways recovered 40.6 % of the ones it missed, the only one of the four designs to clear the bar of a third. PubMed with MeSH terms, its fixed subject headings, came close at 33.2 %, and running the stock queries ten times deeper reached 26.8 %.

![Share of the missed expert includes each search design recovered: rewriting each query three ways 40.6 %, PubMed with MeSH terms 33.2 %, the same queries ten times deeper 26.8 % and plain PubMed 6.5 %, against a bar of one third](/figures/projects/literature-review-pipeline/query-arms-light.svg "Median of three passes. The dashed line marks the bar of a third, set before the test.")

### Screening

On all 16,242 abstracts the screener scored a macro F1 of 0.77, level with the best model in the AgentSLR paper, for $5.67. F1 runs from 0 to 1 and is high only when a screener finds most of a class and puts little else in it. Macro F1 averages it over the include and exclude classes, so a screener cannot score well by passing everything. Mina and the best model reach 0.77 in opposite ways. Mina keeps 83 % of expert includes to that model's 59 %, and the best published model rejects more of the papers the experts rejected.

That trade explains why Mina falls behind on three of the seven pathogens, Ebola, SARS and Zika. The screener is told to pass any abstract it is unsure about, because a wrong exclusion loses a paper for good while a wrong pass costs one more read. On those three many abstracts leave the screener unsure, so Mina passes more of the papers the experts left out and macro F1 counts that against it. In return Mina loses little that matters later, since the screener passes 734 of the 745 papers the experts kept after reading the full text. The comparison is also not exact, because the paper ran its models with more reasoning and its labels are public.

![Macro F1 by pathogen for Mina's screener, with 95 % intervals, against the best published model. Mina is ahead on Nipah and Marburg, level on Lassa and MERS, and behind on SARS, Ebola and Zika](/figures/projects/literature-review-pipeline/pathogens-light.svg "Scored against expert include and exclude decisions. Lines show Mina's 95 % intervals.")

Sending the screener more abstracts in one call can lose relevant papers. At 30 a call it wrongly excluded about 14 more of the 417 expert includes per pass than at 15. A size of 60 passed the test, but a pass above a failed size counts as inconsistent, so the cap stays at 15 ([Appendix A](#a-the-batch-size-rule)).

### Reading

The extractor pulls structured fields out of each paper's full text, scored against the extraction sheets in the AgentSLR release. On the same model it trails AgentSLR's own method slightly, with a field F1 of 0.614 against 0.658 on 140 papers. The whole gap sits in two fields, whether a paper's code is available and whether the disease model it describes is stochastic, meaning it has randomness built in. When a paper does not say, Mina's extractor records nothing, as its rules ask, while the experts recorded an answer. Reading a blank as "no" closes most of the gap with no new model call. Mina flags which kinds of data a paper holds about as well or better, at $0.018 a paper for everything.

### Writing

The verifier was run twice on claims whose right answer is known by construction. Both times it caught all 100 claims whose passage had been edited to contradict them and all 50 claims set beside another paper's passage. It also flagged 10 % of its rulings on 100 claims it had passed before, against a limit of 5 %. Of the 15 claims it flagged, ten were flagged in one pass only, which is run-to-run noise. The other five were flagged in both passes, which suggests the earlier verdicts on them were too lenient, and most of the flags name a detail the sentence adds to its passage.

## Limitations

1. <span id="limitation-1"></span>Most results rest on a few reviews, such as the four behind the 67 key papers in [Where the key papers go](#where-the-key-papers-go), so their intervals are wide.
2. <span id="limitation-2"></span>Expert labels exist only for screening and reading, and only in epidemiology ([Method](#method)). Search and writing are scored against survey citations and a verifier agent, so a model often judges a model.
3. <span id="limitation-3"></span>The key papers are what published surveys chose to cite, which is not the same as every paper that matters ([Method](#method)).
4. <span id="limitation-4"></span>The screening comparison is not like for like, because the paper's models ran with more reasoning and its labels are public ([Screening](#screening)).
5. <span id="limitation-5"></span>Equation 1 assumes independent catches, which search and citations are not, so the estimate of missing papers is rough ([Method](#method), [Appendix B](#b-what-dependence-does-to-equation-1)).

## Next Steps

The next round of work moves from screening, which now loses few key papers, to choosing what to read and what survives triage, where most of them go. Each limitation above has a matching step, and some are within reach of one person while others are not.

1. More reviews will narrow the intervals. Scoring a finished review costs a few dollars, so the limit is finding published surveys to hold out, not money. This is doable.
2. Expert labels beyond screening and reading need experts. Hand-labelling 100 draft sentences would test the verifier directly and is doable. Labels in a second field would need a partner with a labelled dataset, which is out of reach for now.
3. Checking the key papers against what a domain expert would expect needs the same kind of partner, so this one waits.
4. Rerunning Mina's screener at the paper's reasoning settings is doable and would make the comparison fair. A truly unseen test needs labels that were never public, which only a new dataset can give.
5. Stored benchmark reviews have known key papers, so equation 1 can be checked against the true count without any new model calls. This is doable and comes first.

## Technical Notes

Reproducing the benchmarks needs the AgentSLR labels from the paper's release [[6]](#ref-6), an Anthropic API key and a local arXiv index. The index is a 6.6 GB SQLite file built from arXiv's bulk metadata, and it has to exist before the first search. The table gives what each benchmark cost to run, from the project's run log.

| Benchmark                      | Model           | Size                | Cost               |
| ------------------------------ | --------------- | ------------------- | ------------------ |
| Screen every AgentSLR abstract | Haiku           | 16,242 abstracts    | $5.67              |
| Screen a sample with Sonnet    | Sonnet          | per 1,000 abstracts | $5.11              |
| Batch-size test, one pass      | Haiku           | 1,257 abstracts     | \$0.41 to \$0.68   |
| Query rewrites, all runs       | Haiku           | 57 calls            | $0.13              |
| Extract claims, one pass       | Sonnet          | 30 papers           | \$10.15 to \$11.22 |
| Write one review draft         | Opus            | one review          | $2.80 (median)     |
| Score four finished reviews    | Opus and Fable  | 20 calls            | $9.13              |
| Read-more test, three arms     | Sonnet and Opus | 142 calls           | $59.36             |

The full log holds 847 entries between 9 November and 1 December 2026. Their costs sum to $746.74, which counts some resumed runs more than once.

## Appendix

### A. The batch-size rule

Let $\bar{E}_b$ be the mean number of expert includes excluded per pass at $b$ abstracts a call. Each size is judged on

$$
\Delta_b = \bar{E}_b - \bar{E}_{15},
\tag{A1}
$$

and fails when the whole 95 % interval of $\Delta_b$ lies above zero. The rule also checks the number of papers passed on and guards against outright exclusions. The cap rises to 30 or 60 only if that size passes and so does every smaller size above 15, which is why a pass at 60 beside a failure at 30 leaves it at 15.

![Expert includes excluded in each pass at 5, 15, 30 and 60 abstracts a call, with the mean marked. All three passes at 30 sit above all six at 15](/figures/projects/literature-review-pipeline/batches-light.svg "Each dot is one pass over 417 expert includes. Bars mark the mean and the dashed line the mean at 15 a call.")

### B. What dependence does to equation 1

Chapman's estimate assumes a paper's chance of being found by citations does not depend on whether search found it. Here the citation trail starts from papers search found, so a paper search found is more likely to be found again, which inflates $m$ and pulls $\hat{N}$ down. Papers also differ in how easy they are to find, and a well-cited paper is likely to turn up in both catches, which has the same effect. Other kinds of dependence can push the estimate up, so the direction of the error on any one review is not known, and the estimate is reported with that caveat.

## References

1. <span id="ref-1"></span>Borah, R., Brown, A. W., Capers, P. L. and Kaiser, K. A. (2017). Analysis of the time and workers needed to conduct systematic reviews of medical interventions using data from the PROSPERO registry. _BMJ Open_, 7(2), e012545. [doi:10.1136/bmjopen-2016-012545](https://doi.org/10.1136/bmjopen-2016-012545)
2. <span id="ref-2"></span>van de Schoot, R. et al. (2021). An open source machine learning framework for efficient and transparent systematic reviews. _Nature Machine Intelligence_, 3, 125–133. [doi:10.1038/s42256-020-00287-7](https://doi.org/10.1038/s42256-020-00287-7)
3. <span id="ref-3"></span>Khraisha, Q., Put, S., Kappenberg, J., Warraitch, A. and Hadfield, K. (2024). Can large language models replace humans in systematic reviews? Evaluating GPT-4's efficacy in screening and extracting data from peer-reviewed and grey literature in multiple languages. _Research Synthesis Methods_, 15(4), 616–626. [doi:10.1002/jrsm.1715](https://doi.org/10.1002/jrsm.1715)
4. <span id="ref-4"></span>Walters, W. H. and Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. _Scientific Reports_, 13, 14045. [doi:10.1038/s41598-023-41032-5](https://doi.org/10.1038/s41598-023-41032-5)
5. <span id="ref-5"></span>Skarlinski, M. D. et al. (2024). Language agents achieve superhuman synthesis of scientific knowledge. [arXiv:2409.13740](https://arxiv.org/abs/2409.13740)
6. <span id="ref-6"></span>Padarha, S. et al. (2026). Evaluating AI-based scientific knowledge synthesis with epidemiological systematic reviews. [arXiv:2603.22327](https://arxiv.org/abs/2603.22327)
7. <span id="ref-7"></span>Kastner, M., Straus, S. E., McKibbon, K. A. and Goldsmith, C. H. (2009). The capture–mark–recapture technique can be used as a stopping rule when searching in systematic reviews. _Journal of Clinical Epidemiology_, 62(2), 149–157. [doi:10.1016/j.jclinepi.2008.06.001](https://doi.org/10.1016/j.jclinepi.2008.06.001)
8. <span id="ref-8"></span>Chapman, D. G. (1951). Some properties of the hypergeometric distribution with applications to zoological sample censuses. _University of California Publications in Statistics_, 1, 131–160.
