+++
title = "F*** Around and Find Out"
type = "essay"
subtitle = ""
date = 2026-12-05
topics = ["Software engineering", "AI", "Career"]
draft = false
+++
Even though the above-mentioned title is essentially a slur, often used as a warning, I find myself rather motivated by it. Why? Well, you will find out soon enough.

A little background about me, at least for those who don't know me. My name is Narain, and I am an engineer and researcher. Well, that's what my degree will say when I graduate in 2027 (hopefully 🙂). And I think every engineer should love the term F\*\*\* Around and Find Out.

Over the past five years as a student at IIIT, I have taken several courses, taught classes, led teams, built things, and even done some research. Thankfully, my first two years of college passed before the so-called superintelligence, aka AI, became as capable as it is today. Now, it can do things that a reasonably competent third-year student would have spent hours, sometimes even days, working on.

Software engineering, like many other STEM disciplines, involves a lot of repeatable work. Engineers follow established processes, write boilerplate code, implement predefined patterns, and debug familiar problems. Much of this is now within the capabilities of generative AI.

This raises an interesting question: If a machine can do most of the tasks we traditionally associate with engineering, what exactly makes an engineer valuable?

I should clarify that my industry experience is limited, so perhaps some of my observations are premature. I have had the opportunity to intern at a couple of companies and am joining Google this summer. Nevertheless, I think this is a question worth thinking about, especially for those of us entering the industry.

AI has its limitations: cost, energy consumption, scalability, hallucinations, context limitations, and reliability, to name a few. But it is already good enough to automate a substantial portion of everyday technical work. And it will undoubtedly get better. We don't know how much better or where its ceiling lies. As the world becomes increasingly dependent on IT and its services, the way we produce and maintain them is bound to change.

Research is already showing this shift. Peng et al. (2023), in their study on GitHub Copilot, found that developers using AI assistance completed a programming task 55.8% faster than those without it.[^peng] So, this isn't just speculation. AI is already changing how we develop software. And, well, I have also used AI to polish this very blog, so naturally, I am not arguing against using it.

I would argue that engineering, irrespective of the discipline, is fundamentally not about memorising formulas, syntax, or semantics, even though our examinations unfortunately make it seem that way. It is about applying those fundamentals, and application comes through experience.

Think about why engineering students grind LeetCode or why online assessments still dedicate a significant portion of their questions to Data Structures and Algorithms. Is it really because companies expect you to memorise hundreds of problems? Not quite. The idea is to evaluate how you approach unfamiliar problems, reason about complexity, and apply fundamental concepts to situations you may not have encountered before.

Consider programming languages and frameworks. How can anyone realistically remember the syntax of every evolving web framework? React, Angular, Svelte, Next, and whatever comes next. And more importantly, why should you? The objective should not be to memorise how to use a particular framework, but to understand what it does, how it works internally, and what trade-offs it introduces and possibly in the future not worry about what the framework in question is.

With generative AI, producing code has become ridiculously easy. I can ask Claude or ChatGPT to generate hundreds of webpages, and it will do so. The results can be incredibly polished and aesthetically pleasing, most of the times (at least in my experience) good enough to make you overlook what's wrong with them.

This has been my experience with generative tools. They work remarkably well with smaller, well-defined problems. However, as complexity increases, maintaining consistency, architectural integrity, and correctness becomes considerably harder. Does the generated application follow SOLID principles? Is the code maintainable? Are the abstractions justified? You cannot simply assume the answer is yes.

A working application is not necessarily a well-engineered application. Generating a thousand lines of code does not mean you have solved a thousand lines' worth of engineering problems. The 2024 DORA State of DevOps Report makes a similar observation: improvements in individual productivity through AI do not automatically translate into better software delivery performance.[^dora] There is a difference between producing code faster and engineering better software.

So what should a person let's say a first year software engineering student do in such an evolving landscape.

My answer is rather simple. Go primal.

Do stupid things with your laptop. Read code. Build things that nobody asked you to build. Try to recreate software that was considered cool in 2016. Experiment with operating systems, networks, compilers, databases, and whatever else catches your attention Break things. Spend hours figuring out why something doesn't work. Build something inefficiently, realise why it is inefficient, and then figure out how to improve it. Give yourself a little mental instability along the way. Because that experience is what builds an engineer.

There is a temptation, particularly with the current generation of AI tools, to take shortcuts everywhere. I am guilty of this myself. Why spend three hours debugging something when ChatGPT can suggest a solution in thirty seconds? And there is nothing inherently wrong with that. But there is a difference between using AI to accelerate your learning and using AI to avoid learning altogether.

Use it as a tutor, a debugging assistant, or a brainstorming partner, much like Stack Overflow, documentation, and random internet searches have helped developers for years. Question the generated code, read it, modify it, and understand why a particular approach was chosen. The important thing is to retain ownership of the problem.

Don't become a generic developer who can generate generic applications with generic prompts. Become an engineer who understands the fundamentals and uses AI to extend their capabilities.

And perhaps most importantly, learn to think about automation itself. After all, the entire premise of software engineering has always been automation. We build systems to eliminate repetitive work and make things more efficient. UI builders, automated code runners, compiler optimisations, and even seemingly small language features such as records in Java are all examples of this.

The objective has never been to write more code. It has been to solve problems more effectively. AI is simply another step in that direction.

I don't think the future belongs exclusively to those who can write the most code or produce the most impressive demonstrations using AI. It belongs to those who can identify problems, understand systems, experiment with different solutions, and take responsibility for what they build. Become a person augmented with AI.

So, to all the aspiring engineers, students, and developers out there: don't spend your entire college life optimising for the next examination, online assessment, internship, or placement. Build something ridiculous. Explore something unfamiliar. Break your computer (figuratively, preferably). Read source code. Try things you don't understand yet. And when something inevitably goes wrong, don't immediately ask AI to fix it. Find out why.

## Further reading

- Brynjolfsson, E., Chandar, B., & Chen, R. (2025). *Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence.* Stanford Digital Economy Lab.

[^peng]: Peng, S., Kalliamvakou, E., Cihon, P., & Demirer, M. (2023). *The Impact of AI on Developer Productivity: Evidence from GitHub Copilot.* arXiv:2302.06590.
[^dora]: DORA. (2024). *Accelerate State of DevOps Report.* Google Cloud.