---
title: "SMS Spam Detection Using NLP"
company: "Portfolio project"
startDate: "2023-11-01"
endDate: "2023-12-31"
domain: "Natural language processing and cloud deployment"
summary: "A machine learning project that classifies SMS messages as spam or legitimate text, then packages the trained model for serverless inference on AWS."
outcome: "An SGD classifier reached 97.9 % accuracy and a spam F1 of 0.919 on 1,115 held-out messages, then shipped as a Docker image behind AWS Lambda and API Gateway."
thumbnail: "/sprites/projects/sms-spam-detection.png"
hero:
  src: "/figures/projects/sms-spam-detection/hero.webp"
  still: "/figures/projects/sms-spam-detection/hero.png"
  alt: "In an office at sunset, a fox sits beside a phone and a monitor showing two accepted messages and one flagged as spam."
  width: 368
  height: 88
technologies:
  [
    "Python",
    "scikit-learn",
    "NLTK",
    "Docker",
    "AWS ECR",
    "AWS Lambda",
    "API Gateway",
  ]
link: "https://github.com/MrCPJT/SMS-Spam-Detection"
---

## Project Summary

Spam texts range from nuisance adverts to scams that cost people money, and a filter has to stop them without losing the messages people want. A model that scores well in a notebook still protects no one until something can call it.

This project trained an SMS spam filter and took it through to a working service. An SGD classifier reached 97.9 % accuracy and a spam F1 of 0.919 on 1,115 held-out messages, then shipped as a Docker image behind AWS Lambda and API Gateway.

---

## Introduction

**SMS spam.** Spam is unwanted bulk messaging, and by text it ranges from adverts to scams that try to take money or personal details. A filter has to stop as much of it as it can while letting genuine messages through.

**Why it is hard to measure.** Most texts are not spam, so a filter can score high accuracy while missing much of the spam it exists to catch. A filter is better judged on F1 for the spam class, which balances how much spam it catches against how many genuine messages it flags.

**The data.** The SMS Spam Collection is a public set of English text messages, each labelled spam or not spam [[1]](#ref-1). The version used here holds 5,572 messages.

**This project.** The project compares six models on that benchmark, tunes the best one and packages it as a service that answers over HTTP.

## Method

Messages were explored with `pandas` and `matplotlib`, then prepared for modelling. Each message was split into words, reduced to dictionary forms, cleared of common words that carry no signal and turned into a numeric vector.

Six `scikit-learn` models were compared with default settings on a validation set of 1,115 messages. The best was tuned with a grid search over its settings, trained on 80 % of the data and scored once on the 1,115 held-out messages.

The trained model was saved with `pickle` and packaged with its inference code into a Docker image. The image was pushed to AWS Elastic Container Registry and run as an AWS Lambda function, a service that runs code on request without a server to manage. API Gateway put the function behind an HTTP endpoint.

![Diagram of the deployment pipeline from notebook to Docker image, Amazon ECR, AWS Lambda and API Gateway](/figures/projects/sms-spam-detection/deployment-pipeline-light.svg "A Docker image on ECR, run by Lambda behind API Gateway.")

## Results

### Model choice

Of the 5,572 messages, 747 (13.4 %) were spam, and spam messages ran longer, at 139 characters on average against 71. All six models scored 97–98 % accuracy on the validation set, so they were ranked on spam-class F1, where a stochastic gradient descent (SGD) classifier came first at 0.89.

![Density of message length for spam and not-spam messages, with means of 139 and 71 characters marked](/figures/projects/sms-spam-detection/message-length-light.svg "Spam is longer and more tightly clustered, at 139 characters on average against 71.")

![Bar chart of spam-class F1 for six models, led by SGD at 0.89](/figures/projects/sms-spam-detection/model-comparison-light.svg "SGD led six models on spam F1 at 0.89.")

Accuracy alone would have been misleading here. Only 13.4 % of messages are spam, so a model that labelled everything as not spam would already score 86.6 %.

### The final model

The tuned SGD model reached 97.9 % accuracy and an F1 of 0.919 on the held-out messages. The untuned model scored 97.8 % and 0.912, so tuning gave only a marginal gain.

### The service

A test call to the deployed Lambda function took about 109 ms after an 8.5 s cold start, the delay while AWS starts a fresh copy of the container.

## Limitations

1. <span id="limitation-1"></span>The data is one public collection of English texts, so the scores say little about spam sent today or in other languages ([Introduction](#introduction)).
2. <span id="limitation-2"></span>Tuning gave only a marginal gain, so the result rests mostly on the choice of model ([The final model](#the-final-model)).
3. <span id="limitation-3"></span>The cold start adds 8.5 s to the first call after a quiet spell ([The service](#the-service)).
4. <span id="limitation-4"></span>Nothing watches the model once deployed, so a change in what spam looks like would go unnoticed.

## Next Steps

The project has ended, so these steps describe how a maintained version would differ. Each limitation above has a matching step.

1. Scoring the model on newer messages would show how far it has drifted from the benchmark.
2. Models that read word order are the next thing to compare, since tuning the current one gained little.
3. Keeping one copy of the function warm would remove the cold start, at a small running cost.
4. A light monitoring loop would track the share of messages flagged, send false positives for review and trigger retraining when either moves.

## Technical Notes

The repository documents the Poetry environment, the NLTK data bundled with the image, the Docker build, the ECR push, the Lambda setup and the API Gateway integration.

## References

1. <span id="ref-1"></span>Almeida, T. A., Gómez Hidalgo, J. M. and Yamakami, A. (2011). Contributions to the study of SMS spam filtering: new collection and results. _Proceedings of the 11th ACM Symposium on Document Engineering_, 259–262. [doi:10.1145/2034691.2034742](https://doi.org/10.1145/2034691.2034742)
