---
title: "Mathematically Modelling Microbial Interactions"
company: "University of Exeter"
startDate: "2022-09-01"
endDate: "2023-05-31"
domain: "Mathematical biology, Bayesian inference, and dynamical systems"
summary: "A final-year project modelling interactions between Staphylococcus aureus and Pseudomonas aeruginosa in co-culture."
outcome: "Bayesian fits of a two-species Lotka-Volterra model and a bifurcation analysis showed where co-existence gives way to P. aeruginosa out-competing S. aureus."
thumbnail: "/sprites/projects/mathematically-modelling-microbial-interactions.png"
hero:
  src: "/figures/projects/mathematically-modelling-microbial-interactions/hero.webp"
  still: "/figures/projects/mathematically-modelling-microbial-interactions/hero.png"
  alt: "A fox sits beside a computer plotting two population curves. The colours match the microbes and equations on the chalkboard."
  width: 368
  height: 88
technologies:
  [
    "R",
    "Stan",
    "Hamiltonian Monte Carlo",
    "MCMC",
    "generalised Lotka-Volterra",
    "MATCONT",
  ]
link: "https://github.com/MrCPJT/Mathematically-Modelling-Microbial-Interactions"
---

## Project Summary

Two species of bacteria grown in the same dish can compete, help each other, or switch between the two as conditions change, but counts of each over time show only the result. A mathematical model fitted to those counts puts a number on how strongly each species affects the other.

This final-year project at the University of Exeter fitted such a model to new growth data for _Staphylococcus aureus_ and _Pseudomonas aeruginosa_, grown alone and together. The model, known as a two-species Lotka-Volterra model, tracks how far each species limits itself and the other, and once fitted it showed where co-existence gives way to _P. aeruginosa_ out-competing _S. aureus_.

---

## Introduction

The bacteria in a gut or an infected wound live as a community, in which species compete for food, feed one another, or harm one another, and the balance between them can shift as conditions change. This project studies one pair, _S. aureus_ and _P. aeruginosa_, in co-culture, where both grow in the same medium.

Counts of two species over time show how each population moved but not why, because a fall in one species could come from slower growth, from crowding by its own kind, or from harm done by the other, and each explanation can fit the same counts. The generalised Lotka-Volterra model gives each species a growth rate, a term for how it limits itself, and a term for how each other species affects it. It has been fitted to time series of gut bacteria to study their stability [[1]](#ref-1), and then used to analyse infection by _Clostridium difficile_ [[2]](#ref-2), [[3]](#ref-3). Its pairwise form has limits, since one fixed term per pair does not always capture microbes that interact through the chemicals they release [[4]](#ref-4).

This project fits a two-species Lotka-Volterra model to new data from each species grown alone (mono-culture) and from both together, with Bayesian estimates that give a range of plausible values for every parameter. It then asks which change in the parameters moves the system from co-existence to one species winning.

## Method

Before fitting any new data I learned the models by reproducing published results, which came from an 11-species Lotka-Volterra model of the gut [[1]](#ref-1), [[3]](#ref-3) and from pairwise and mechanistic models of two species that interact through one or two shared chemicals [[4]](#ref-4). Only the mechanistic models track those chemicals, whereas the pairwise ones leave them out.

The new data held four sets of bacterial counts, covering each species grown alone and together, with six replicates per set and 14 hourly measurements in each, from hour 0 to hour 13. I averaged the replicates, partly to remove missing values, and divided each average by its value at hour 0 before fitting.

A Bayesian fit starts from a prior, the spread of values assumed for each parameter, and updates it with the data to give a posterior, the spread that remains plausible. The fits here were made through RStan in Stan [[5]](#ref-5), which samples the posterior with Hamiltonian Monte Carlo, using Cauchy priors and 15 to 20 independent chains of 25,000 to 30,000 iterations with half discarded as warm-up. Rhat, which compares the spread within chains with the spread between them, was 1.00 or 1.01 for every parameter, so the chains agreed.

The model has six parameters, with a growth rate and a self-limiting term for each species and two cross terms for the effect of each species on the other. The mono-culture data gave the growth rates and the self-limiting terms, and four cases then fitted the cross terms to the co-culture data, differing in which of the other parameters were refitted as well.

![Diagram of the four parameter estimation cases. A fit to mono-culture data gives growth rates and self-limiting terms, then case 1a refits the cross terms, 1b the cross terms and growth rates, 1c the cross terms and self-limiting terms, and 1d all six parameters](/figures/projects/mathematically-modelling-microbial-interactions/workflow-light.svg "Four cases differ in which parameters are refitted.")

I then found the nullclines of the fitted model (the curves where one species stops changing) and its equilibria (the points where both do) by hand, and classified each equilibrium as stable, where the populations settle, or unstable. A bifurcation analysis in MATCONT [[6]](#ref-6) located the point where the long-run outcome changes.

## Results

### The data

Both species grew over the 13 hours when each was alone, but together _S. aureus_ collapsed while _P. aeruginosa_ surged late in the run.

![Two panels of bacteria per mL on a log scale over 13 hours, for S. aureus and P. aeruginosa, each grown alone and in co-culture. In co-culture S. aureus peaks at hour 7 and falls, while P. aeruginosa climbs past 10 to the 12](/figures/projects/mathematically-modelling-microbial-interactions/co-culture-data-light.svg "In co-culture, S. aureus collapses while P. aeruginosa surges.")

### The fitted model

Grown alone, _S. aureus_ had the higher estimated growth rate, at 1.01 per hour (95 % credible interval 0.91 to 1.14) against 0.88 (0.77 to 1.01) for _P. aeruginosa_. Of the four co-culture cases, only case 1d, which refitted everything, captured the late surge in _P. aeruginosa_, although it overshoots the data before hour 10. It raised _P. aeruginosa_'s growth rate to 1.12 (1.11 to 1.14), above its whole interval when grown alone, while _S. aureus_'s rate of 0.97 (0.92 to 1.02) stayed inside its own. The difference suggests that the interaction changes how fast _P. aeruginosa_ grows and not only how the two species crowd each other.

![Two panels of the four fitted models against mean co-culture data. On the P. aeruginosa panel cases 1a and 1b level off near 10 to the 4 and case 1c is still climbing past it, while case 1d overshoots the early data and then follows it to about 10 to the 6](/figures/projects/mathematically-modelling-microbial-interactions/model-fits-light.svg "Only the fully refitted case follows the late P. aeruginosa surge.")

### Loss of co-existence

The two species can co-exist only while _P. aeruginosa_ limits _S. aureus_ less than it limits itself. Where its two effects are equal, the equilibrium with both species meets the one without _S. aureus_ and the two swap stability in a transcritical bifurcation, past which _P. aeruginosa_ out-competes _S. aureus_. All four fitted cases lie past that point, so _S. aureus_ dies out in each. The panels below plot one species against the other, with arrows for the direction in which the model moves.

![Four phase planes, one per co-culture case, with nullclines, direction field, the fitted trajectory and the mean data. Each trajectory ends at the stable node where S. aureus is zero](/figures/projects/mathematically-modelling-microbial-interactions/phase-planes-light.svg "All four cases settle where S. aureus dies out.")

## Limitations

The fits rest on one set of growth conditions, with six replicates of each culture, and their parameters describe those conditions only. A two-species Lotka-Volterra model describes the interaction by fixed pairwise terms, which may miss effects that run through released chemicals. Only the fully refitted case matched the late surge, but it also has the most free parameters, so a better fit is partly to be expected, and every fit used the same set of priors.

## Next Steps

The project has ended, but new lab data from other conditions would show whether the fitted dynamics hold beyond this experiment, and a comparison with a mechanistic model that tracks a shared chemical would test whether the pairwise form is enough. Scoring the four cases in a way that penalises extra parameters, and testing how sensitive each fit is to the choice of prior, would show whether the full refit earns its extra freedom.

## Technical Notes

The repository documents the modelling workflow, holds the scripts for the published models that were reproduced first, and points to the full project PDF for derivations and discussion.

## References

1. <span id="ref-1"></span>Stein, R. R. et al. (2013). Ecological modeling from time-series inference: insight into dynamics and stability of intestinal microbiota. _PLoS Computational Biology_, 9(12), e1003388. [doi:10.1371/journal.pcbi.1003388](https://doi.org/10.1371/journal.pcbi.1003388)
2. <span id="ref-2"></span>Jones, E. W. and Carlson, J. M. (2018). In silico analysis of antibiotic-induced _Clostridium difficile_ infection: remediation techniques and biological adaptations. _PLoS Computational Biology_, 14(2), e1006001. [doi:10.1371/journal.pcbi.1006001](https://doi.org/10.1371/journal.pcbi.1006001)
3. <span id="ref-3"></span>Jones, E. W. and Carlson, J. M. (2019). Steady-state reduction of generalized Lotka-Volterra systems in the microbiome. _Physical Review E_, 99(3), 032403. [doi:10.1103/PhysRevE.99.032403](https://doi.org/10.1103/PhysRevE.99.032403)
4. <span id="ref-4"></span>Momeni, B., Xie, L. and Shou, W. (2017). Lotka-Volterra pairwise modeling fails to capture diverse pairwise microbial interactions. _eLife_, 6, e25051. [doi:10.7554/eLife.25051](https://doi.org/10.7554/eLife.25051)
5. <span id="ref-5"></span>Carpenter, B. et al. (2017). Stan: a probabilistic programming language. _Journal of Statistical Software_, 76(1). [doi:10.18637/jss.v076.i01](https://doi.org/10.18637/jss.v076.i01)
6. <span id="ref-6"></span>Dhooge, A., Govaerts, W. and Kuznetsov, Y. A. (2003). MATCONT: a MATLAB package for numerical bifurcation analysis of ODEs. _ACM Transactions on Mathematical Software_, 29(2), 141–164. [doi:10.1145/779359.779362](https://doi.org/10.1145/779359.779362)
