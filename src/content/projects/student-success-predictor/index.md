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

A student who drops out of university often shows signs of it early, in their grades, their finances, or the route they took in. If those signs can be read at enrolment and after the first year, an institution can offer academic, social, or financial support before the student leaves.

This project trained ten classifiers to predict whether a student graduates, drops out, or is still enrolled when their course should have ended. Random Forest, which pools many decision trees, scored best on students held back from training when all features were used. It got 76 % of outcomes right, against about 50 % for always predicting graduation, and scored 0.68 out of 1 on macro F1, which weighs the three outcomes equally. A refitted version then ran as a web service on AWS, Amazon's cloud, until I shut it down to save its running cost.

---

## Introduction

Institutions are judged largely on how well their students do, which gives them a reason to keep the ones at risk of leaving without finishing. Which students those are is hard to predict, since outcomes depend on many things at once, from a student's background and finances to their first-year grades. The three outcomes, or classes, are also unequal in size, so a model can reach a good accuracy by favouring the largest.

Realinho et al. (2022) built a dataset from a Portuguese higher education institution, covering students on degrees from agronomy and design to nursing and management [[1]](#ref-1). It records what was known at enrolment, such as academic path, demographics, and economic factors, together with grades at the end of the first and second semesters. This project compares ten classifiers on that dataset, retrains the best one, and deploys it as a web service.

## Method

The dataset covers 4,424 students with 34 features (the facts recorded about each student) and three outcomes, and it was split 60/20/20 into 2,654 training, 885 validation, and 885 test students. Correlation and mutual information, a measure of how much knowing one feature says about the outcome, picked out the 20 weakest features, and every model was trained both with and without them.

Each student's record was turned into a row of numbers with `DictVectorizer` and rescaled to between zero and one, because the Naive Bayes models accept no negative values. Ten classifiers were trained on the training set and compared on the validation set, namely logistic regression, a decision tree, Random Forest, k-nearest neighbours (KNN), stochastic gradient descent (SGD), two support vector classifiers (SVC), and three Naive Bayes (NB) variants. Each was scored on accuracy, cross-validated accuracy (within the validation set), precision, recall, ROC AUC (from predicted labels and not probabilities), and F1. Precision is how often a predicted outcome was right and recall is the share of students with an outcome who were found, while F1 combines the two. The last four scores were averaged evenly over the three outcomes (macro-averaged), so that a small class counts as much as a large one.

## Results

### The data

Half of the students graduated, at 2,209, while 1,421 dropped out and 794 were still enrolled. Graduation rates also varied with the application mode, the route by which a student came in. Among the seven modes with at least 100 students, the rate ran from 62 % for those admitted in the first phase to 29 % for those admitted as over 23.

![Bar chart of student outcome counts: graduate 2,209, dropout 1,421, enrolled 794](/figures/projects/student-success-predictor/outcome-classes-light.svg "Graduate 2,209, dropout 1,421 and enrolled 794.")

![Stacked bars of outcome shares for the seven application modes with at least 100 students, with graduation rates from 62 % for first-phase entry to 29 % for over-23 entry](/figures/projects/student-success-predictor/application-mode-light.svg "Outcomes for the seven application modes with at least 100 students. The number under each name is its student count.")

### Model choice

On the validation set with all 34 features, Random Forest scored best overall, with 76 % accuracy and macro-averaged precision of 0.72, recall of 0.67, and F1 of 0.68. Logistic regression matched its accuracy, the two support vector classifiers came within one point, SGD scored 74 %, and the other five scored 66–71 %. Always predicting "graduate" would score about 50 %, so the models learned more than which class is largest, and they spread further on macro F1, from 0.68 down to 0.48.

![Bar chart of macro F1 for ten classifiers, led by Random Forest at 0.68](/figures/projects/student-success-predictor/model-comparison-light.svg "Validation scores for the ten classifiers, trained on all 34 features.")

Dropping the 20 weakest features helped some models, with SVC reaching a macro F1 of 0.69, but it took Random Forest from 76 % to 74 % accuracy and from 0.68 to 0.65 on macro F1. I kept Random Forest with all 34 features, although the SVC without the weak ones was 0.01 ahead of it on macro F1.

## Deployment

The chosen model became a web service in the four steps shown below. A training script refitted Random Forest, now with 300 trees, on the training and validation sets together, and saved it with the `DictVectorizer` that turns a record into numbers. A second script loads the two and answers requests through the web framework Flask. Flask's own server is meant only for development, so the service ran under `waitress`, a server for live use that also works on Windows, where the project was written.

![Diagram of the deployment in four steps. The script train.py turns the data into a model, the Dockerfile packs the model into an image, and the command eb create deploys it to Elastic Beanstalk, which holds the image, a running container, and a public address. A POST request to /predict then gets the answer 1.0, which means graduate](/figures/projects/student-success-predictor/deployment-pipeline-light.svg#narrow "The blue tile is the model, and the shaded part ran on AWS.")

Docker packed the second script, the model, and a fixed version of every library they need into an image, from which the service can be started on any computer with Docker, free of conflicts with whatever else is installed there. The command `eb create` handed the rest to AWS Elastic Beanstalk, which built the image again from the project folder, started a container (a running copy of the image), and gave it a public address. A test script then sent one student's record to that address, and the exchange is shown here with three of the record's 34 fields.

```text
request  POST /predict
         {"scholarship_holder": 0.0,
          "age_at_enrollment": 19.0,
          "unemployment_rate": 13.9,
          …}
reply    {"outcome": 1.0}
```

An outcome of 1 stands for graduate, 0 for dropout, and 2 for enrolled. This student did graduate but was also in the training data, so the reply shows that the service worked and not how good the model is.

## Limitations

The data comes from one Portuguese institution, so the model may not carry over to others. Macro recall is 0.67 against 76 % accuracy, a gap that appears when a model misses more students in the smaller classes, and here those are the dropouts and still-enrolled students whom support would target. The service returned only a predicted outcome, and the probabilities behind it were never calibrated (checked against how often each outcome happened), which leaves no clear threshold of risk at which to act. Nothing checks whether the model errs more for some groups of students than for others. The repository records neither the served model's test scores nor the reason for its 300 trees. The service was set up, built, and released by hand, without automated tests, monitoring of its own, or any check on who was calling it.

## Next Steps

The project has ended, but a version for real use would search over the settings on the training data and record the test scores, to show how good the served model is. Weighting the smaller classes during training would trade some accuracy for catching more students at risk, and calibrating the model's probabilities would let support be tied to a clear threshold. A fairness review would compare error rates across groups of students before any use, and testing the model on data from another institution, which needs a partner, would show whether it carries over. If the service went back online, a test before each release and a key for each caller would come first.

## Technical Notes

The repository includes the original notebook, the train, validation, and test splits, the training script, the Flask service, and the Dockerfile, and its README gives the commands for running the service locally and records how it was deployed.

## References

1. <span id="ref-1"></span>Realinho, V., Machado, J., Baptista, L. and Martins, M. V. (2022). Predicting student dropout and academic success. _Data_, 7(11), 146. [doi:10.3390/data7110146](https://doi.org/10.3390/data7110146)
