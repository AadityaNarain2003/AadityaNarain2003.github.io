+++
title = "My Weird Introduction to Affective Computing"
type = "essay"
subtitle = ""
date = 2026-12-10
topics = ["Affective computing", "Virtual reality", "Research"]
draft = false
+++
Ever since I joined SERC in the summer of 2024, I have wanted to work on Virtual Reality, design cool games and maybe even get one onto the Quest Store. The latter hasn't happened yet, but I did design some cool games.

Since then, I have worked on a space game, some maze generation algorithms, an art gallery, a dark game and a couple of random things here and there. It has been complex, mind-blowing and genuinely interesting. What I didn't realise until much later was that a lot of this work was related to *affective computing*. And I think that's the whole beauty of research: the formalisation, at least for me, came a little late, but now when I read something in the field, it gives me immense clarity.

The idea here is to give a brief overview of affective computing to someone who isn't familiar with it, and for me to put my own understanding out there. I will cite some of the work I find alluring along the way.

## So what is affective computing?

Affective computing sits somewhere between psychology, human–computer interaction, engineering and a lot of data processing. I come from the engineering end, and I believe a good part of the community does too.

The term was coined by Rosalind Picard at the MIT Media Lab, who defined it as "computing that relates to, arises from, or deliberately influences emotions."[^picard]

The word *emotion* is doing a lot of loose work in that definition, and what an emotion actually *is* remains an open question. In practice the field studies **affect**, an umbrella term that covers short-lived emotions, but also longer-lasting moods, attitudes, personality, and states such as stress, boredom or engagement.[^handbook] So here is a definition that fits my understanding a little better:

> Affective computing is the study and engineering of computational systems that detect, model, express or influence affect (emotions, moods, attitudes, personality and related states such as stress or engagement) in humans and in artificial agents, using theories from psychology to define what is being computed.

One of my favourite passages from *The Oxford Handbook of Affective Computing* captures why that last clause matters:

> "Although psychologists can afford the luxury of describing emotion in broad, abstract terms, computer scientists must get down to brass tacks. For machines to reason about a phenomenon, it must be representable in a formal language and manipulated by well-defined operations."[^handbook]

That's the job of an engineer working on affect: take a fuzzy, contested idea and turn it into something a machine can represent and compute.

## Models of emotion

To compute emotion, you first have to pick a model of what an emotion is. That choice decides your labels, your model and often your whole architecture. There are three families you'll run into constantly.

**Discrete (basic) emotion models** treat emotions as a small set of distinct categories, such as Ekman's anger, disgust, fear, happiness, sadness and surprise.[^ekman] For an engineer this becomes a *classification* problem, and most facial expression recognition systems are built this way: given a face, output one of six (or seven, with "neutral") labels.

**Dimensional models** place emotions in a continuous space instead. Russell's *circumplex* model uses two axes, **valence** (pleasant to unpleasant) and **arousal** (calm to excited).[^russell] The **PAD** model adds a third, **dominance** (in control to overpowered).[^pad] Dominance is what separates anger from fear: both are unpleasant and intense, but you feel in control when angry and helpless when afraid. Here emotion recognition becomes a *regression* problem. A common way to collect these labels is the **Self-Assessment Manikin (SAM)**, a pictorial questionnaire where people rate their own pleasure, arousal and dominance using little cartoon figures.[^sam] SAM is a measurement tool rather than a model, and it is what datasets like DEAP use to label people's responses to music videos.[^deap]

**Appraisal models** ask a different question: not *which* emotion, but *why*. They say an emotion arises from how a person **evaluates an event against their goals**: Does it matter to me? Is it good or bad for what I want? Who caused it? Can I cope with it?[^lazarus] The same rain makes a farmer in a drought happy and someone heading to an outdoor wedding annoyed, because they appraise it differently. Well-known psychological appraisal theories include Lazarus's, Scherer's and the **OCC** model of Ortony, Clore and Collins.[^occ] Computer scientists have then built *computational* appraisal models on top of these theories, such as **EMA**, which reads appraisals straight off a virtual agent's plans and goals.[^ema] According to Gratch and Marsella, appraisal theory is the most influential theory of emotion in affective computing today, at least when it comes to modelling and generating emotion in artificial agents.[^handbook] For *detecting* emotion in people, discrete and dimensional labels are still far more common.

These families aren't completely separate, either. An appraisal model's output has to be expressed *as something*, so many computational models map their appraisals onto discrete labels, onto PAD dimensions, or both. Appraisal explains the cause; discrete and dimensional models describe the result.

## Looking at the field through a lens

I really like how Vinciarelli and Mohammadi organised *personality computing* using the **Brunswik lens model**.[^vinciarelli] Brunswik's idea is that an inner state is never observed directly. It gets *externalised* as observable cues (tone of voice, posture, facial movement), those cues are *perceived* by an observer, and the observer *attributes* a state based on what they perceived.[^brunswik]

Vinciarelli and Mohammadi applied it to one part of affect, personality, but I think the same lens applies to affect more broadly. It splits the field into three problems:

1. **Recognition:** inferring the state a person *actually* has from their behaviour. The ground truth is usually self-report, such as a SAM rating or a questionnaire. *Example: predicting a participant's self-reported stress from their heart rate and skin conductance.*
2. **Perception:** predicting the state *other people attribute* to someone from observable behaviour. The ground truth is observer judgements. *Example: predicting how a panel of annotators would rate the emotion in a speech clip.*
3. **Synthesis:** generating cues in an artificial agent so that people perceive the intended state. *Example: a virtual character in VR whose face, voice and posture make players read it as afraid.*

The distinction between the first two is subtle but important. Many emotion datasets are labelled by external annotators, so models trained on them are really learning *perception* (how someone comes across) rather than *recognition* (how they actually feel). The lens makes that difference explicit.


## Where to go from here

This was supposed to be a short introduction, so I'll stop here. If you want to dig deeper, *The Oxford Handbook of Affective Computing* is a great starting point,[^handbook] and the references below are all worth a read. Some good venues to follow are the journal **IEEE Transactions on Affective Computing (TAC)**, the **International Conference on Affective Computing and Intelligent Interaction (ACII)**, and **ACM ICMI** (the International Conference on Multimodal Interaction). For the VR side, **IEEE VR** and **ACM CHI** publish plenty of related work.

[^picard]: Picard, R. W. (1997). *Affective Computing.* MIT Press.
[^handbook]: Calvo, R. A., D'Mello, S., Gratch, J., & Kappas, A. (Eds.). (2015). *The Oxford Handbook of Affective Computing.* Oxford University Press.
[^ekman]: Ekman, P. (1992). An argument for basic emotions. *Cognition and Emotion, 6*(3–4), 169–200.
[^russell]: Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology, 39*(6), 1161–1178.
[^pad]: Mehrabian, A., & Russell, J. A. (1974). *An Approach to Environmental Psychology.* MIT Press.
[^sam]: Bradley, M. M., & Lang, P. J. (1994). Measuring emotion: The Self-Assessment Manikin and the semantic differential. *Journal of Behavior Therapy and Experimental Psychiatry, 25*(1), 49–59.
[^deap]: Koelstra, S., Mühl, C., Soleymani, M., Lee, J.-S., Yazdani, A., Ebrahimi, T., Pun, T., Nijholt, A., & Patras, I. (2012). DEAP: A database for emotion analysis using physiological signals. *IEEE Transactions on Affective Computing, 3*(1), 18–31.
[^lazarus]: Lazarus, R. S. (1991). *Emotion and Adaptation.* Oxford University Press.
[^occ]: Ortony, A., Clore, G. L., & Collins, A. (2022). *The Cognitive Structure of Emotions* (2nd ed.). Cambridge University Press. (First edition 1988.)
[^ema]: Gratch, J., & Marsella, S. (2004). A domain-independent framework for modeling emotion. *Cognitive Systems Research, 5*(4), 269–306.
[^vinciarelli]: Vinciarelli, A., & Mohammadi, G. (2014). A survey of personality computing. *IEEE Transactions on Affective Computing, 5*(3), 273–291.
[^brunswik]: Brunswik, E. (1956). *Perception and the Representative Design of Psychological Experiments.* University of California Press.