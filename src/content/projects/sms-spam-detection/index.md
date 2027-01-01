---
title: "SMS Spam Detection Using NLP"
company: "Portfolio project"
startDate: "2023-11-01"
endDate: "2023-12-31"
domain: "Natural language processing and cloud deployment"
summary: "A machine learning project that classifies SMS messages as spam or legitimate text, then packages the trained model for serverless inference on AWS."
outcome: "An SGD classifier reached 97.9 % accuracy and a spam F1 of 0.919 on 1,115 held-out messages, and a version of it, scored differently, shipped as a Docker image behind AWS Lambda and API Gateway."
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

A spam filter has to stop unwanted texts without losing the messages that people want, and a model that scores well in a notebook still protects no one until other software can call it.

This project trained an SMS spam filter and took it through to a working service. The best of six models reached 97.9 % accuracy on 1,115 held-out messages and an F1 of 0.919 for spam, where 1 is perfect, although some of those messages also appeared in training. A version of it then shipped as a Docker image behind AWS Lambda and API Gateway.

---

## Introduction

Unwanted bulk messages sent by text range from nuisance adverts to scams that try to take money or personal details. A spam filter sorts each message into spam or not spam, and since most texts are not spam, it can score high accuracy while missing much of the spam it exists to catch. Accuracy is a poor guide for this reason, and F1 for the spam class is a better one, because it balances how much spam a filter catches against how many genuine messages it flags.

The SMS Spam Collection, published in 2011, is a public set of English text messages, each labelled spam or not spam [[1]](#ref-1), and the version used here holds 5,572 messages. This project compares six models on that data, tunes the best one, and packages it as a service that answers over HTTP.

## Method

Messages were explored with `pandas` and `matplotlib` and then prepared for modelling. Each message was split into words, reduced to dictionary forms, cleared of common words that carry no signal, and turned into a vector of word counts, which ignores word order and gives less weight to words found in many messages.

The messages were split at random into 60 % for training, 20 % for validation, and 20 % held out, leaving 1,115 messages in each of the last two sets. Six `scikit-learn` models were trained with default settings and compared on the validation set, after which a grid search, which tries every combination of listed settings, ran for the best one on the training and validation messages together. The final model kept the loss function that the search picked but not its other settings, and was trained on those same messages and scored on the held-out set.

A separate script retrained the model for deployment, and that copy was saved with `pickle` and packaged with its inference code into a Docker image, which holds everything needed to run it. The image was pushed to Elastic Container Registry (ECR), the image store of Amazon Web Services (AWS), and run on AWS Lambda, a service that runs code on request without a server to manage. API Gateway gave the function an HTTPS address that other programs can call.

![Diagram of the deployment pipeline from training script to Docker image, Amazon ECR, AWS Lambda and API Gateway](/figures/projects/sms-spam-detection/deployment-pipeline-light.svg "A Docker image on ECR, run by Lambda behind API Gateway.")

## Results

### Model choice

Of the 5,572 messages, 747 (13.4 %) were spam. Spam messages ran longer, at 139 characters on average against 71, though the models were given only the words and never the length.

![Density of message length for spam and not-spam messages, with means of 139 and 71 characters marked](/figures/projects/sms-spam-detection/message-length-light.svg "The height of each curve is the share of that class in a 10-character band. Dashed lines mark the averages.")

All six models scored 97–98 % accuracy on the validation set, where a model that labelled everything as not spam would already score 86.6 %. Accuracy could not separate them, so they were ranked on F1 for the spam class, on which a stochastic gradient descent (SGD) classifier, a linear model named after the way it is trained, came first at 0.89.

![Bar chart of spam-class F1 for six models, led by SGD at 0.89](/figures/projects/sms-spam-detection/model-comparison-light.svg "SGD led six models on spam F1. SVM is a support vector machine and KNN is k-nearest neighbours.")

### The final model

The final SGD model reached 97.9 % accuracy and an F1 of 0.919 on the held-out messages. The untuned model had scored 97.8 % and 0.912, so tuning gained only one or two more correct answers in 1,115.

The data holds 403 duplicate rows, which were not removed before the split. As a result, 130 of the 1,115 held-out messages, including 32 of the 150 spam ones, have the same text as a message used for training, so the scores are likely to be higher than they would be on wholly unseen messages.

### The service

A test call to the deployed Lambda function took about 109 ms after an 8.5 s cold start, the delay while AWS starts a fresh copy of the container. The service runs a version of the model trained by a separate script, and it receives each message without the cleaning described in [Method](#method), so the held-out scores do not apply to it exactly.

## Limitations

The data is one public collection of English texts, so the scores say little about spam sent today or in other languages, and with duplicate messages on both sides of the split they are not a clean test on unseen text either. The model counts words and ignores their order, and since tuning it gained almost nothing, any real improvement probably needs another kind of model. The deployed model was never scored in the form that it runs in, its cold start adds 8.5 s to the first call after a quiet spell, and nothing watches it for a change in what spam looks like.

## Next Steps

The project has ended, but a maintained version would remove duplicate messages before the split and score the model again, and would apply the same cleaning in the service as in training, so that the deployed model could be scored directly. Scoring the model on newer messages, in English and in other languages, would show how far its scores fall from the ones here, while models that read word order are the next thing to compare. For the service itself, keeping one copy of the function warm would remove the cold start at a small running cost. A light monitoring loop could also track the share of messages flagged and the number flagged by mistake, triggering retraining when either moves and sending the mistakes for review.

## Technical Notes

The repository documents the Poetry environment, the NLTK data bundled with it, the Docker build, the ECR push, the Lambda setup, and the API Gateway integration.

## References

1. <span id="ref-1"></span>Almeida, T. A., Gómez Hidalgo, J. M. and Yamakami, A. (2011). Contributions to the study of SMS spam filtering: new collection and results. _Proceedings of the 11th ACM Symposium on Document Engineering_, 259–262. [doi:10.1145/2034691.2034742](https://doi.org/10.1145/2034691.2034742)
