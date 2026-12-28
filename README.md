<p>
<picture>
  <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="assets/banner/mobile.png">
  <source media="(max-width: 600px)" srcset="assets/banner/mobile.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/banner/sunset.png">
  <img src="assets/banner/sunset.gif" width="100%" alt="Mohamed Rami Kethiri, AI Engineer &amp; Cybersecurity Engineer. Pixel art portrait in front of the Louvre pyramid at sunset, Paris.">
</picture>
</p>

**I build AI systems, security tools and software products, from early prototypes to deployment.**

Paris, France · EPITA · [LinkedIn](https://www.linkedin.com/in/mohamedrami-kethiri) · [Projects](#selected-projects) · [Contact](#contact)

## About

I'm an engineer trained at EPITA, with a background in cybersecurity and systems, and nearly four years at Sirius Space Services, in the space industry.

I now build complete AI products, from data model to deployment. My work covers RAG systems, LLM agents and SaaS. I care most about the parts that decide whether people can trust them: what a model may access, when it has to ask, and how its results are measured.

## Selected projects

<!-- PROJECTS:START -->
### <picture><img src="assets/projects/icon-afterleak.png" width="28" align="top" alt=""></picture> AfterLeak

**Turns a data breach notice into a personal recovery plan.** Public beta.

<a href="https://afterleak.vercel.app/"><img src="assets/projects/afterleak-review.png" width="640" alt="AfterLeak review screen: it quotes the sentence “Passwords were not affected” and asks the reader to confirm what it means."></a>

**Problem.** Breach notices are hard to read, and they rarely tell people what to do first.

**What I built.** An engine that runs entirely in the browser: it reads text, PDF and email files, works out which data was exposed, asks when a sentence is unclear, then orders the actions. No account, no server. An optional local model improves the reading.

**Evidence.** A [published benchmark](https://github.com/enamont94/AfterLeak/blob/main/docs/BENCHMARK_RESULTS.md) on 178 unseen notices, labeled by AI: about 74% micro-F1, still short of the 95% goal.

[Open AfterLeak](https://afterleak.vercel.app/) · [Source code](https://github.com/enamont94/AfterLeak) · MIT license

*TypeScript, React, ONNX Runtime Web, PDF.js, Playwright*

### <picture><img src="assets/projects/icon-kodo.png" width="28" align="top" alt=""></picture> Kodo

**A coding agent for GitHub repositories, usable from a phone.** Pre-release.

**Problem.** Letting a model change code is easy. Keeping control of what gets published is harder.

**What I built.** An agent loop with file tools, a disposable Docker sandbox that runs the tests without network access when a worker is available, and a mandatory diff review. The model has no tool to publish or merge, and known secret formats are masked.

**Evidence.** [What is verified, and what is not yet](https://github.com/enamont94/kodo/blob/main/docs/verification.md) (in French).

[Source code](https://github.com/enamont94/kodo)

*Python, FastAPI, PostgreSQL, Redis, Docker, Next.js, Gemini API*

### <picture><img src="assets/projects/icon-fityourresume.png" width="28" align="top" alt=""></picture> FitYourResume

**Helps candidates prepare and track targeted job applications.** Live, closed source.

**Problem.** Tailoring every application takes time, and AI writing tools tend to invent experience.

**What I built.** The full SaaS product, from database to billing. Generated résumés and letters are checked against the candidate's own facts, and unsupported claims are removed or flagged.

[Open FitYourResume](https://fityourresume.com)

*TypeScript, Next.js, Supabase, PostgreSQL row-level security, Stripe, OpenRouter*

### <picture><img src="assets/projects/icon-bobo-news.png" width="28" align="top" alt=""></picture> Bobo News

**A French news site with an automated editorial pipeline.** Live.

**Problem.** Automated writing is only useful if weak or unsupported articles are stopped before publication.

**What I built.** Scheduled jobs that collect and group sources, write a draft, then review it in a separate pass, with a different model by default. If the reviewer finds a blocking problem or is unavailable, the article is not published automatically.

[Open Bobo News](https://bobo-news.com)

*TypeScript, Next.js, Cloudflare Workers, D1, R2, Workers AI*

### <picture><img src="assets/projects/icon-bloom.png" width="28" align="top" alt=""></picture> Bloom

**An iOS companion app for a connected bracelet.** Prototype, closed source, not yet validated on the real bracelet.

**Problem.** Raw bracelet data is hard to decode, and easy to over-interpret.

**What I built.** A decoder for the bracelet's Bluetooth protocol, the iOS app, and analysis algorithms that answer “unavailable” instead of guessing when data is missing. It is not a medical device.

*Swift, TypeScript, Bluetooth Low Energy*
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

<!-- CONTRIBUTIONS:START -->
## Contributions

<img src="assets/contributions.svg" width="100%" alt="5,573 contributions over 221 active days in the last year, drawn as a landscape crossed by a pixel art character.">

5,573 contributions over 221 active days in the last year. One block is one active day, one column is one week, and gold marks the busiest days. Redrawn weekly from my public GitHub calendar.
<!-- CONTRIBUTIONS:END -->

## Contact

Working on AI that has to be both useful and safe? I'd be glad to compare notes: [write to me on LinkedIn](https://www.linkedin.com/in/mohamedrami-kethiri).

<img src="assets/footer.png" width="100%" alt="Always building. The same character seen from behind, with a laptop, facing Paris at night.">

[LinkedIn](https://www.linkedin.com/in/mohamedrami-kethiri) · [AfterLeak](https://afterleak.vercel.app/) · [Kodo](https://github.com/enamont94/kodo)
