---
title: "Predicting Student Success"
company: "Portfolio project"
startDate: "2023-10-01"
endDate: "2023-11-30"
domain: "Education analytics and multiclass classification"
summary: "A student outcome prediction project using higher-education enrolment, demographic, socioeconomic, and academic performance data."
outcome: "Random Forest scored best of ten classifiers on the validation set, with 76 % accuracy and a macro-averaged F1 of 0.68 across three student outcomes."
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

This project trained classifiers to predict whether a student graduates, drops out or is still enrolled at the end of their course. Random Forest scored best of ten classifiers on the validation set, with 76 % accuracy and a macro-averaged F1 of 0.68 across three student outcomes.

---

## Introduction

**Dropout.** A student drops out when they leave a degree without finishing it. Institutions track the rate closely, because the success of their students is much of how their quality is judged.

**Why prediction is hard.** Outcomes depend on many things at once, from a student's background and finances to their first-year grades, and no single one decides. The three outcomes are also unequal in size, so a model can score well by favouring the largest class.

**The data.** Realinho and colleagues built a dataset from a Portuguese higher education institution, covering students on degrees from agronomy and design to nursing and management [[1]](#ref-1). It records what was known at enrolment, such as academic path, demographics and economic factors, together with grades at the end of the first and second semesters.

**This project.** The project compares ten classifiers on that dataset, tunes the best one and serves it as a web service.

## Method

The dataset covers 4,424 students with 34 features and three outcomes, and it was split 60/20/20 into 2,654 training, 885 validation and 885 test students. Exploratory analysis looked at categorical and numerical features with `matplotlib` and `seaborn`. Correlation and mutual information, a measure of how much knowing one feature says about the outcome, picked out the 20 weakest features to test leaving out.

Feature matrices were built with `DictVectorizer` and rescaled to between zero and one, because the Naive Bayes models accept no negative values. Ten classifiers were trained on the training set and compared on the validation set, among them logistic regression, a decision tree, Random Forest, nearest neighbours, SGD, two support vector classifiers and three Naive Bayes variants. Each was scored on accuracy, cross-validated accuracy, precision, recall, ROC AUC and F1, with the last four averaged evenly over the three outcomes.

The best model was tuned with `GridSearchCV`, retrained on the training and validation sets together and checked on the test set. It was then served locally with Flask and `waitress`, packaged with Docker and deployed to AWS Elastic Beanstalk.

## Results

### The data

Half the students graduated, at 2,209. Another 1,421 dropped out and 794 were still enrolled. Graduation rates varied widely by how a student applied, from about 29 % to 62 % across application modes.

![Bar chart of student outcome counts: graduate 2,209, dropout 1,421, enrolled 794](/figures/projects/student-success-predictor/outcome-classes-light.svg "Graduate 2,209, dropout 1,421 and enrolled 794.")

![Stacked bars of outcome shares for the seven application modes with at least 100 students, with graduation rates from 62 % for first-phase entry to 29 % for over-23 entry](/figures/projects/student-success-predictor/application-mode-light.svg "Graduation rate runs from about 29 % to 62 % across application modes.")

### Model choice

Random Forest scored best overall, with 76 % accuracy and macro-averaged precision 0.72, recall 0.67 and F1 0.68. Logistic regression matched its accuracy, the two support vector classifiers came within one point, and the decision tree, nearest-neighbour and Naive Bayes models scored 66–71 %. A baseline that always predicted "graduate" would score 49.9 %, so the result is well above chance.

![Bar chart of macro F1 for ten classifiers, led by Random Forest at 0.68](/figures/projects/student-success-predictor/model-comparison-light.svg "Random Forest led ten classifiers on macro F1 at 0.68.")

Dropping the 20 weakest features changed scores very little, so all 34 were kept. On the test set the tuned model scored close to its validation scores, which suggests it was not overfitting.

## Limitations

1. <span id="limitation-1"></span>The data comes from one Portuguese institution, so the model may not carry over to others ([Introduction](#introduction)).
2. <span id="limitation-2"></span>Macro recall of 0.67 means the model misses a share of students in the smaller classes, the ones support would target ([Model choice](#model-choice)).
3. <span id="limitation-3"></span>The model's probabilities were never calibrated, so there is no clear threshold at which to act ([Method](#method)).
4. <span id="limitation-4"></span>Nothing checks whether the model errs more for some groups of students than others.
5. <span id="limitation-5"></span>The cloud service was shut down to avoid ongoing cost, so the model now runs only locally ([Technical Notes](#technical-notes)).

## Next Steps

The project has ended, so these steps describe what a version for real use would need. Each limitation above has a matching step.

1. Testing the model on data from another institution would show whether it carries over, which needs a partner institution.
2. Weighting the smaller classes during training would trade some accuracy for catching more students at risk.
3. Calibrating the model's probabilities would let support be tied to a clear threshold, not to a bare class.
4. A fairness review would compare error rates across groups of students before any use.
5. The Docker image can be redeployed whenever a live service is needed.

## Technical Notes

The repository includes the original notebook, the train, validation and test splits, the training script, the Flask prediction service, the Dockerfile and the Elastic Beanstalk deployment notes. The cloud service referenced in the README was later shut down to avoid ongoing cost.

## References

1. <span id="ref-1"></span>Realinho, V., Machado, J., Baptista, L. and Martins, M. V. (2022). Predicting student dropout and academic success. _Data_, 7(11), 146. [doi:10.3390/data7110146](https://doi.org/10.3390/data7110146)
