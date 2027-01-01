---
title: "SMS Spam Detection Using NLP"
company: "Portfolio project"
startDate: "2023-11-01"
endDate: "2023-12-31"
domain: "Natural language processing and cloud deployment"
summary: "A machine learning project that classified SMS messages as spam or legitimate text, then ran the trained model on AWS as a serverless web service."
outcome: "An SGD classifier reached 97.9 % accuracy and a spam F1 of 0.919 on 1,115 held-out messages, and a separately trained version of it ran on AWS Lambda behind API Gateway, in a service that is now offline."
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

This project trained an SMS spam filter and took it through to a working service. The best of six models reached 97.9 % accuracy on 1,115 held-out messages and an F1 of 0.919 for spam, where 1 is perfect, although some of those messages also appeared in training. A version of it then ran on AWS, Amazon's cloud, as a web service that is no longer online.

---

## Introduction

Unwanted bulk messages sent by text range from nuisance adverts to scams that try to take money or personal details. A spam filter sorts each message into spam or not spam, and since most texts are not spam, it can score high accuracy while missing much of the spam it exists to catch. Accuracy is a poor guide for this reason, and F1 for the spam class is a better one, because it balances how much spam a filter catches against how many genuine messages it flags.

The SMS Spam Collection, published in 2011, is a public set of English text messages, each labelled spam or not spam [[1]](#ref-1), and the version used here holds 5,572 messages. This project compares six models on that data, tunes the best one, and packages it as a service that answers over HTTP.

## Method

Messages were explored with `pandas` and `matplotlib` and then prepared for modelling. Each message was split into words, reduced to dictionary forms, cleared of common words that carry no signal, and turned into a vector of word counts, which ignores word order and gives less weight to words found in many messages.

The messages were split at random into 60 % for training, 20 % for validation, and 20 % held out, leaving 1,115 messages in each of the last two sets. Six `scikit-learn` models were trained with default settings and compared on the validation set, after which a grid search, which tries every combination of listed settings, ran for the best one on the training and validation messages together. The final model took only some of the settings that the search picked, its loss function among them, and was trained on those same messages and scored on the held-out set.

## Results

### Model choice

Of the 5,572 messages, 747 (13.4 %) were spam. Spam messages ran longer, at 139 characters on average against 71, though the models were given only the words and never the length.

![Density of message length for spam and not-spam messages, with means of 139 and 71 characters marked](/figures/projects/sms-spam-detection/message-length-light.svg "The height of each curve is the share of that class in a 10-character band. Dashed lines mark the averages.")

All six models scored 97–98 % accuracy on the validation set, where a model that labelled everything as not spam would already score 86.6 %. Accuracy could not separate them, so they were ranked on F1 for the spam class, on which a stochastic gradient descent (SGD) classifier, a linear model named after the way it is trained, came first at 0.89.

![Bar chart of spam-class F1 for six models, led by SGD at 0.89](/figures/projects/sms-spam-detection/model-comparison-light.svg "SGD led six models on spam F1. SVM is a support vector machine and KNN is k-nearest neighbours.")

### The final model

The final SGD model reached 97.9 % accuracy and an F1 of 0.919 on the held-out messages. The untuned model had scored 97.8 % and 0.912, so tuning gained only one or two more correct answers in 1,115.

The data holds 403 duplicate rows, which were not removed before the split. As a result, 130 of the 1,115 held-out messages, including 32 of the 150 spam ones, have the same text as a message used for training, so the scores are likely to be higher than they would be on wholly unseen messages.

## Deployment

Deploying the model took the four steps shown below, beginning with a separate script that cleaned the messages, trained the classifier again, and saved it to a file with `pickle`. Docker then packed that copy and the code that answers requests into an image, which holds everything needed to run them. The image builds on one from AWS that can also answer requests on an ordinary computer, so it could be tested before it was uploaded.

![Diagram of the deployment in four steps. The script model.py turns the data into a model, the Dockerfile packs the model into an image, and the command docker push sends the image to ECR. Lambda runs it as a container, and API Gateway gives the container a public address. A POST request to /predict then gets the answer 0, which means not spam](/figures/projects/sms-spam-detection/deployment-pipeline-light.svg#narrow "The blue tile is the model, and each shaded box is an AWS service.")

Three AWS services then shared the work that a single one did for the [student success model](/projects/student-success-predictor/). Elastic Container Registry (ECR) stored the image, because that is where Lambda, the service that runs the code, takes its images from. Lambda starts a container (a running copy of the image) when a request arrives and drops it after a quiet spell, which leaves no server to manage. API Gateway gave the code a public HTTPS address, and this is a request that a test script sent there, with the reply.

```text
request  POST /predict
         {"url": "Hello World!"}
reply    0
```

The field is named `url` but holds the text of the message, and 0 stands for not spam.

Starting a container on demand has a cost known as the cold start, because the first request waits while Lambda starts the container and the code loads `scikit-learn` and the model. In a recorded test that wait was 8.5 s and the answer itself took 109 ms. Later requests skip the wait for as long as the container is kept.

## Limitations

The data is one public collection of English texts, so the scores say little about spam sent today or in other languages, and with duplicate messages on both sides of the split they are not a clean test on unseen text either. The model counts words and ignores their order, and since tuning it gained almost nothing, any real improvement probably needs another kind of model. The deployed model read each message without the cleaning that the training messages went through, and it was never scored in that form. The service was set up by hand, through commands and the AWS console, with no automated tests, no check on who was calling it, and nothing that watched for a change in what spam looks like.

## Next Steps

The project has ended, but a maintained version would remove duplicate messages before the split and score the model again, and would apply the same cleaning in the service as in training, so that the deployed model could be scored directly. Scoring the model on newer messages, in English and in other languages, would show how far its scores fall from the ones here, while models that read word order are the next thing to compare. For the service itself, keeping one container running would avoid most cold starts at a small cost, and leaving the notebook's packages out of the image would make it smaller. A light monitoring loop could also track the share of messages flagged and the number flagged by mistake, triggering retraining when either moves and sending the mistakes for review.

## Technical Notes

The repository includes the notebook, the training script, the Lambda function, the Dockerfile, and the NLTK data that the cleaning needs. Its README gives the commands for running the image locally and records, with screenshots, how each AWS service was set up.

## References

1. <span id="ref-1"></span>Almeida, T. A., Gómez Hidalgo, J. M. and Yamakami, A. (2011). Contributions to the study of SMS spam filtering: new collection and results. _Proceedings of the 11th ACM Symposium on Document Engineering_, 259–262. [doi:10.1145/2034691.2034742](https://doi.org/10.1145/2034691.2034742)
