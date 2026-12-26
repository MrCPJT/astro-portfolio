---
title: "Predicting Student Success"
company: "Portfolio project"
startDate: "2023-10-01"
endDate: "2023-11-30"
domain: "Education analytics and multiclass classification"
summary: "A student outcome prediction project using higher-education enrolment, demographic, socioeconomic, and academic performance data."
outcome: "With all 34 features, Random Forest scored best of ten classifiers on the validation set, with 76 % accuracy and a macro-averaged F1 of 0.68 across three student outcomes."
thumbnail: "/sprites/projects/student-success-predictor.png"
hero:
  src: "/figures/projects/student-success-predictor/hero.webp"
  still: "/figures/projects/student-success-predictor/hero.png"
  alt: "A fox sits beside a graduation cap and books where three paths cross an autumn campus."
  width: 368
  height: 88
technologies:
  [
    "Python",
    "scikit-learn",
    "Flask",
    "waitress",
    "Docker",
    "AWS Elastic Beanstalk",
  ]
link: "https://github.com/MrCPJT/Student-Success-Predictor"
---

## Project Summary

A student who drops out of university often shows signs of it early, in their grades, their finances or the route they took in. If those signs can be read at enrolment and after the first year, an institution can offer academic, social or financial support before the student leaves.

This project trained ten classifiers to predict whether a student graduates, drops out or is still enrolled when their course should have ended. Random Forest, which pools many decision trees, scored best on students held back from training when all features were used. It got 76 % of outcomes right, against about 50 % for always predicting graduation, and scored 0.68 out of 1 on macro F1, which weighs the three outcomes equally.

---

## Introduction

**Dropout.** A student drops out when they leave a degree without finishing it. Institutions want the dropout rate low, because they are judged largely on how well their students do.

**Why prediction is hard.** Outcomes depend on many things at once, from a student's background and finances to their first-year grades, and no single one decides. The three outcomes, or classes, are also unequal in size, so a model can reach a good accuracy by favouring the largest.

**The data.** Realinho and colleagues built a dataset from a Portuguese higher education institution, covering students on degrees from agronomy and design to nursing and management [[1]](#ref-1). It records what was known at enrolment, such as academic path, demographics and economic factors, together with grades at the end of the first and second semesters.

**This project.** The project compares ten classifiers on that dataset, retrains the best one and serves it as a web service.

## Method

The dataset covers 4,424 students with 34 features (the facts recorded about each student) and three outcomes, and it was split 60/20/20 into 2,654 training, 885 validation and 885 test students. Correlation and mutual information, a measure of how much knowing one feature says about the outcome, picked out the 20 weakest features, and every model was trained both with and without them.

Each student's record was turned into a row of numbers with `DictVectorizer` and rescaled to between zero and one, because the Naive Bayes models accept no negative values. Ten classifiers were trained on the training set and compared on the validation set. They were logistic regression, a decision tree, Random Forest, k-nearest neighbours (KNN), stochastic gradient descent (SGD), two support vector classifiers (SVC) and three Naive Bayes (NB) variants. Each was scored on accuracy, cross-validated accuracy (within the validation set), precision, recall, ROC AUC (from predicted labels, not probabilities) and F1. Precision is how often a predicted outcome was right, recall is the share of students with an outcome who were found, and F1 combines the two. The last four scores were averaged evenly over the three outcomes (macro-averaged), so a small class counts as much as a large one.

A training script then refitted Random Forest with 300 trees on the training and validation sets together. It was served locally with Flask and `waitress` as a web service that returns one predicted outcome per student, packaged with Docker and deployed to AWS Elastic Beanstalk, a cloud host.

## Results

### The data

Half the students graduated, at 2,209. Another 1,421 dropped out and 794 were still enrolled. Graduation rates also varied with the application mode, the route a student came in by. Among the seven modes with at least 100 students, the rate ran from 62 % for those admitted in the first phase to 29 % for those admitted as over 23.

![Bar chart of student outcome counts: graduate 2,209, dropout 1,421, enrolled 794](/figures/projects/student-success-predictor/outcome-classes-light.svg "Graduate 2,209, dropout 1,421 and enrolled 794.")

![Stacked bars of outcome shares for the seven application modes with at least 100 students, with graduation rates from 62 % for first-phase entry to 29 % for over-23 entry](/figures/projects/student-success-predictor/application-mode-light.svg "Outcomes for the seven application modes with at least 100 students. The number under each name is its student count.")

### Model choice

On the validation set with all 34 features, Random Forest scored best overall, with 76 % accuracy and macro-averaged precision 0.72, recall 0.67 and F1 0.68. Logistic regression matched its accuracy, the two support vector classifiers came within one point, SGD scored 74 % and the other five scored 66–71 %. Always predicting "graduate" would score about 50 %, so the models learned more than which class is largest. They spread further on macro F1, from 0.68 down to 0.48.

![Bar chart of macro F1 for ten classifiers, led by Random Forest at 0.68](/figures/projects/student-success-predictor/model-comparison-light.svg "Validation scores for the ten classifiers, trained on all 34 features.")

Dropping the 20 weakest features helped some models, with SVC reaching a macro F1 of 0.69, but took Random Forest from 76 % to 74 % accuracy and from 0.68 to 0.65 on macro F1. I kept Random Forest and all 34 features.

## Limitations

1. <span id="limitation-1"></span>The data comes from one Portuguese institution, so the model may not carry over to others ([Introduction](#introduction)).
2. <span id="limitation-2"></span>Macro recall is 0.67 against 76 % accuracy, a gap that appears when a model misses more students in the smaller classes, here the dropouts and still-enrolled students whom support would target ([Model choice](#model-choice)).
3. <span id="limitation-3"></span>The service returns only a predicted outcome, and the probabilities behind it were never calibrated (checked against how often each outcome happened), so there is no clear threshold of risk at which to act ([Method](#method)).
4. <span id="limitation-4"></span>Nothing checks whether the model errs more for some groups of students than others.
5. <span id="limitation-5"></span>The cloud service was shut down to avoid ongoing cost, so the model now runs only locally ([Technical Notes](#technical-notes)).
6. <span id="limitation-6"></span>The served model has 300 trees, more than the one compared here, and the repository records neither its test scores nor a search over its settings ([Method](#method)).

## Next Steps

The project has ended, so these steps describe what a version for real use would need. Each limitation above has a matching step.

1. Testing the model on data from another institution would show whether it carries over, which needs a partner institution.
2. Weighting the smaller classes during training would trade some accuracy for catching more students at risk.
3. Calibrating the model's probabilities would let support be tied to a clear threshold, not to a bare class.
4. A fairness review would compare error rates across groups of students before any use.
5. The Docker image can be redeployed whenever a live service is needed.
6. Searching the settings on the training data and recording the test scores would show how good the served model is.

## Technical Notes

The repository includes the original notebook, the train, validation and test splits, the training script, the Flask prediction service, the Dockerfile and the Elastic Beanstalk deployment notes. The cloud service has been shut down, so the address in the README no longer works.

## References

1. <span id="ref-1"></span>Realinho, V., Machado, J., Baptista, L. and Martins, M. V. (2022). Predicting student dropout and academic success. _Data_, 7(11), 146. [doi:10.3390/data7110146](https://doi.org/10.3390/data7110146)
