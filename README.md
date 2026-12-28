<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/banner-mobile-dark.svg">
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="assets/banner-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img src="assets/banner-static.png" width="100%" alt="Mohamed Rami Kethiri: AI Engineering, Cybersecurity, Product Building">
</picture>

**I build AI systems, security tools and software products, from early prototypes to deployment.**

Paris, France · EPITA · [LinkedIn](https://www.linkedin.com/in/mohamedrami-kethiri) · [Projects](#selected-projects) · [Contact](#contact)

## About

I'm an engineer trained at EPITA, with a background in cybersecurity and systems, and nearly four years at Sirius Space Services, in the space industry.

I now build complete AI products, from data model to deployment. My work covers RAG systems, LLM agents and SaaS. I care most about the parts that decide whether people can trust them: what a model may access, when it has to ask, and how its results are measured.

## Selected projects

<!-- PROJECTS:START -->
### AfterLeak

**Turns a data breach notice into a personal recovery plan.** Public beta.

<a href="https://afterleak.vercel.app/"><img src="assets/projects/afterleak-review.png" width="560" alt="AfterLeak review screen: it quotes the sentence “Passwords were not affected” and asks the reader to confirm what it means."></a>

**Problem.** Breach notices are hard to read, and they rarely tell people what to do first.

**What I built.** An engine that runs entirely in the browser: it reads text, PDF and email files, works out which data was exposed, asks when a sentence is unclear, then orders the actions. No account, no server. An optional local model improves the reading.

**Evidence.** [Published benchmark](https://github.com/enamont94/AfterLeak/blob/main/docs/BENCHMARK_RESULTS.md), including the targets it still misses.

[Open AfterLeak](https://afterleak.vercel.app/) · [Source code](https://github.com/enamont94/AfterLeak) · MIT license

<sub>TypeScript · React · ONNX Runtime Web · PDF.js · Playwright</sub>

### Kodo

**A coding agent for GitHub repositories, usable from a phone.** Pre-release.

**Problem.** Letting a model change code is easy. Keeping control of what gets published is harder.

**What I built.** An agent loop with file tools, a disposable Docker sandbox that runs tests without network access, and a mandatory diff review. The model has no tool to publish, merge or read secrets.

**Evidence.** [What is verified, and what is not yet](https://github.com/enamont94/kodo/blob/main/docs/verification.md) (in French).

[Source code](https://github.com/enamont94/kodo)

<sub>Python · FastAPI · PostgreSQL · Redis · Docker · Next.js · Gemini API</sub>

### FitYourResume

**Helps candidates prepare and track targeted job applications.** Live, closed source.

**Problem.** Tailoring every application takes time, and AI writing tools tend to invent experience.

**What I built.** The full SaaS product, from database to billing. Generated résumés and letters are checked against the candidate’s own facts, and unsupported claims are refused.

[Open FitYourResume](https://fityourresume.com)

<sub>TypeScript · Next.js · Supabase · PostgreSQL row-level security · Stripe · OpenRouter</sub>

### Bobo News

**A French news site with an automated editorial pipeline.** Live.

**Problem.** Automated writing is only useful if weak or unsupported articles are stopped before publication.

**What I built.** Scheduled jobs that collect and group sources, draft with one model and review with another. If the reviewer finds a blocking problem or is unavailable, nothing is published.

[Open Bobo News](https://bobo-news.com)

<sub>TypeScript · Next.js · Cloudflare Workers · D1 · R2 · Workers AI</sub>
<!-- PROJECTS:END -->

## Technical expertise

- **AI and machine learning:** LLM agents and tool use, Model Context Protocol, model evaluation on unseen data, in-browser inference
- **Software engineering:** TypeScript, Python, React, Next.js, FastAPI, PostgreSQL
- **Cybersecurity:** security governance, risk management, identity and access management, threat modeling, privacy by design
- **Infrastructure and deployment:** Docker, GitHub Actions, Vercel, Cloudflare Workers, Supabase
- **Product and automation:** API integrations, subscription billing, scheduled pipelines, end-to-end testing

<!-- OPEN_SOURCE:START -->
<!-- OPEN_SOURCE:END -->

## Current work

- **AfterLeak 1.0:** the next step is testing it with people and on real letters, not only on benchmarks.
- **Kodo:** proving the whole path, from request to pull request, against live services.
- **Questions I'm exploring:** how can an agent work on a codebase without the authority to publish? How should a model show that it isn't sure?

## Contact

Working on AI that has to be both useful and safe? I'd be glad to compare notes: [write to me on LinkedIn](https://www.linkedin.com/in/mohamedrami-kethiri).
