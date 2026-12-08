# podcast-agent

A daily research briefing, delivered as a podcast. You sign in, add a topic and a time of day, and every day before that time a pipeline searches the last 24 hours of news, writes a five-minute script with an LLM (Gnani's Evon or Google's Gemini), voices it with Gnani TTS and emails you a link to the episode.

**Live:** https://35.234.214.222.sslip.io (sign-up is limited to 10 new accounts a day and 3 briefings per account, see [Limits](#limits))

![Demo: signing in, adding a briefing on AI regulation in Europe, watching the agent search, write and record, then playing the episode](demo.gif)

*A real episode. The wait is sped up, it took 50 seconds.*

Two small [LangChain](https://www.langchain.com) agents do the research and the writing. The research and the voice are the workload. The project is mostly about the system around them: one queue per stage, retries that never pay twice for the same step, and a pipeline that scales stage by stage. In load tests it went from 4 to 70 episodes a minute.

```mermaid
flowchart LR
    B[Browser] --> F[Next.js]
    F -- "/api" --> A[API<br/>FastAPI]
    A --> DB[(Postgres)]
    S[Scheduler<br/>every 30 s] --> DB
    S --> R[[podcast.research]] --> RW[Research workers<br/>Tavily + Evon or Gemini]
    RW --> T[[podcast.tts]] --> TW[TTS worker<br/>Gnani TTS]
    TW --> S3[(MinIO / S3<br/>mp3)]
    S --> E[[podcast.email]] --> MW[Mailers<br/>SMTP]
    RW --> DB
    TW --> DB
    MW --> DB
    R -. "on failure" .-> D[[podcast.dead]]
    T -.-> D
    E -.-> D
```

One episode through the system:

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant DB as Postgres
    participant Q as RabbitMQ
    participant R as Research worker
    participant T as TTS worker
    participant M as Mailer
    S->>DB: briefing due within 30 min: create the day's episode
    S->>Q: episode id on podcast.research
    Q->>R: episode id
    R->>R: one agent picks the searches (Tavily, last 24 h, up to 3), one writes the script
    R->>DB: save the script
    R->>Q: episode id on podcast.tts
    Q->>T: episode id
    T->>T: split into chunks of at most 2,000 chars, voice each
    T->>DB: save the mp3 in S3, episode ready
    S->>DB: at the delivery time: ready episodes not yet emailed
    S->>Q: episode id on podcast.email
    Q->>M: episode id
    M->>DB: email sent, save emailed_at
```

## Design

- **Generate 30 minutes early, deliver on time.** The scheduler queues each briefing 30 minutes before its time and queues the email at the time itself. A spike like 1,000 briefings at 08:00 is spread over the half hour before, and the email still arrives at 08:00.
- **Each briefing stores its next run as a UTC time.** The time zone maths happens once, when `next_run_at` is set, and the scheduler only asks the database for briefings with `next_run_at` before now plus 30 minutes. That is one range query on an index, so only the due subset is read, however many briefings exist. Working it out from `daily_time` instead would mean converting every briefing's local time on every tick.
- **One queue and one service per stage.** Research, TTS and email have different limits (the LLM's token quota, Gnani's TTS concurrency, SMTP), so each stage scales on its own with `--scale` and its own concurrency setting.
- **Messages carry only the episode id.** The state lives in Postgres. Every handler first checks whether its step is already done, so a redelivered message changes nothing.
- **A retry never pays twice.** The script is saved before the TTS step, and the mp3 is written to the same key on a retry. An episode that fails at TTS is retried from TTS, without a new search or LLM call.
- **The scheduler is the safety net.** Every 30 s it also re-queues episodes with no progress for 10 minutes (a crashed worker or a lost publish), on the stage they are missing, and marks them failed after 3 attempts. A unique (briefing, day) key makes a second episode for the same day impossible.
- **Async workers.** Each worker process keeps `CONCURRENCY` messages in flight (aio-pika, prefetch = concurrency) and runs the blocking handlers in threads. One process does the work of many, see run 6 below.
- **Quorum queues and a dead-letter queue.** A message whose handler fails goes to `podcast.dead`, and the scheduler retries the episode. So does one that keeps crashing its worker, after 3 deliveries, instead of looping.
- **Each user sees only their own data.** Sign-in is a signed JWT in an httpOnly cookie. Every query is filtered by the owner, and another user's briefing or episode answers 404, so it isn't even revealed to exist.
- **Two small agents, on LangChain.** The first version was a hand-written tool-calling loop, and LangChain now runs it.
  - **Research.** The LLM gets the topic and a `search` tool. It chooses its own queries, sees titles and snippets of what each search found, and decides whether to search again or stop. Tavily runs the searches, and the writer gets the full text of everything found. If that is nothing, the topic itself is searched.
  - **Writing.** The LLM hands its script in as a tool call, checked by a Pydantic model. An empty script, or one that repeats a paragraph, goes back with the reason for one rewrite, so no TTS is paid for it.
  - **The limits are in code, not in the prompt.** 3 searches and 3 LLM calls for research and 2 LLM calls for the script, so at most 20 LLM calls per episode, counting its 3 retries.
  - Both implement the interfaces below, so the handler didn't change.
- **Two LLMs, one setting.** `LLM_PROVIDER=evon|gemini` picks the chat model in `research/llm.py`, and the rest of the code uses either the same way. Evon has an OpenAI-compatible API, so it runs on LangChain's OpenAI model. Gemini offers one too, but it signs its tool calls and wants the signature back, which that model drops, so it runs on LangChain's Gemini model. **The live deployment runs on Gemini** (`gemini-3.5-flash-lite`, set with `GEMINI_MODEL`), because testing used up the daily token quota of my Evon account. Switching back is that one setting.
- **Every paid API behind a small interface.** `Searcher`, `ScriptWriter`, `Synthesizer` and `EmailSender` each have a real and a fake implementation, chosen at start-up. `FAKE_APIS=true` swaps Tavily, the LLM, Gnani TTS and SMTP for fakes with the measured latencies, so the whole pipeline runs and is load tested without spending credits.
- **A frontend that shows the pipeline.** Next.js and Tailwind, without a component library. Adding a briefing opens its page, which follows the episode from research to ready. The player seeks by asking the API for part of the mp3 (HTTP Range), and the light or dark theme is remembered.
- **Metrics.** The API serves `/metrics` (users, briefings, episodes by status, generation time, email delay, read from Postgres) and Prometheus scrapes RabbitMQ's queue depths. A provisioned Grafana dashboard shows where the backlog sits.
- **An email for every failed request.** The API counts every response of 400 or above by route and status, except the "not signed in" ones that every visitor gets. Grafana checks the count every 30 s and emails me, so a bug users hit doesn't wait until someone reports it.
- **Logs in one place.** On the server, every container logs to Google Cloud's Logs Explorer through Docker's `gcplogs` driver, with no extra container. A redeploy doesn't delete them, and searching for an episode id follows it through every worker.

## Load tests

`scripts/load.py` inserts N briefings due at the same moment and times every episode until it is emailed. All on one laptop, with fakes at the latencies measured on the real APIs (research 8 s, TTS 4.6 s per chunk, 3 chunks per episode, email 0.8 s).

| Run | Briefings | Research | TTS | Throughput | Queued to ready, median / max | Where the backlog was |
|---|---|---|---|---|---|---|
| 1 | 20 | 1 process | 1 process | 4.2 /min | 153 s / 284 s | tts |
| 2 | 20 | 4 processes | 1 process | 4.2 /min | 153 s / 284 s | tts |
| 3 | 40 | 4 processes | 4 processes | 16.4 /min | 84 s / 146 s | tts |
| 4 | 80 | 4 processes | 8 processes | 27.6 /min | 98 s / 174 s | research |
| 6 | 80 | **1 async process × 16** | 16 processes | 62.2 /min | 50 s / 77 s | tts |
| 7 | 100 | 1 async process × 16 | **1 async process × 20** | **70.5 /min** | 50 s / 85 s | tts |
| 8 | 100 | 1 async process × 16 | 1 async process × 16 | 57.2 /min | 63 s / 105 s | tts |

- **TTS is the bottleneck,** as the numbers predict. 4.2 episodes a minute matches 60 / 13.8 s, and more research workers change nothing (run 2). The backlog just moves to the tts queue.
- **The bottleneck moves when a stage scales.** With 8 TTS copies, research becomes the limit (run 4, the same with 16 copies).
- **Async workers did more than extra processes.** One research process with 16 episodes in flight beat four single-message processes, 62.2 against 27.6 a minute (run 6).
- **Run 7 is the most Gnani's plan allows, run 8 is how the app runs now.** Gnani takes 20 TTS WebSockets at once per account, and the TTS worker uses 16, which leaves a few for testing. After that, the next limits are research at 16 in flight (~120 a minute) and then the mailer.

On the real API, a 4.4-minute episode took 16.5 s of TTS for 3 chunks over one WebSocket and is a 2.1 MB mp3 at 64 kbps. 20 WebSockets at once barely slowed each other down: a short text took 3.1 s each (median), against 2.8 s alone. So 16 at once should voice about 58 episodes a minute, close to run 8. It is one short burst, not a long run.

## Script quality

`make eval` scores the scripts the writer makes. It isn't part of the tests: it calls the real LLMs and gives a score instead of pass or fail. It writes 3 scripts on each of 5 topics, always from the same saved articles, and a stronger LLM (`gemini-3.6-flash`) lists every claim in them.

| 15 scripts on Gemini | At first | Now |
|---|---|---|
| Scripts with no off-topic story | 5 | **13** |
| Scripts of 4 to 6 minutes | 10 | **13** |
| Claims backed by the articles | 99% | **99%** (346 of 350) |

- **The search was the problem, not the writing.** The first scripts were true but wandered: one on startup funding in Bengaluru told a story about fighter jets. A stricter prompt kept them on topic but cut them to 3 minutes on average, because there weren't enough good articles. Briefings had a category then (general, news or finance) that set the kind of search. Measured on the same 5 topics, general found 32 articles that were on topic, news 12 and finance 2. So now every search is general, and the prompt is the old one.
- **The judge had to be checked too.** It called stories off topic that weren't in the script, and of the first 10 claims it rejected, at least 6 were in the articles. Now it must quote what it talks about, code checks that the quote is real, and rejected claims get a second look.

### What shaped the prompt

- **A structure instead of a word count.** A greeting, the most relevant stories and a closing gave better scripts than asking for a number of words.
- **Instructions in prose, data in tags.** LLMs mirror the format of a prompt, so instructions written as bullets tend to come back as bullets.
- **A short episode stays short.** Asking for more length when there are few sources only adds padding.
- **The agent is told today's date.** Without it, it once searched for news from 2023.
- **Broken scripts are rejected.** One that is empty or repeats a paragraph goes back to the LLM, so no TTS is paid for it.

Each search uses Tavily's general search, the last 24 hours and advanced depth, leaves out social sites (Facebook, Instagram, LinkedIn, Reddit, Quora, Pinterest, TikTok, Threads), drops stubs under 300 characters and orders sources by relevance.

## Limits

- **My Evon account has 100,000 tokens a day.** Researching and writing one episode took 5,100 and 5,900 tokens in two runs, so that is about 17 to 19 episodes a day.
- **Gnani allows 20 TTS WebSockets at once per account,** so there is one TTS worker, with 16. Whether Tavily and the LLM keep up at that rate isn't tested.
- **Free quotas are now the ceiling, not speed.** Tavily's free plan has 1,000 credits a month, and an episode's 2 or 3 searches cost 4 to 6, so about 160 to 250 episodes a month. Gmail sends about 500 emails a day.
- **Quotas,** because the public deployment spends my credits: 3 briefings per account (one episode per briefing a day, so at most 3 episodes a day per user) and 10 new accounts a day.
- **The agents only research and write.** The order of the stages is fixed in code, which keeps an episode's cost and retries predictable.
- **The script check only catches broken scripts.** Nothing in the app verifies that a script is true, on topic or long enough. The eval measures it, but only when it is run.

## Running it

Needs Podman (or Docker) with Compose, [uv](https://docs.astral.sh/uv/) and Node. Gnani and Tavily API keys and a Gmail app password for the real APIs.

```sh
cp .env.example .env    # set the keys and passwords
make up                 # builds both images, starts Postgres, MinIO, RabbitMQ, API, scheduler, the three workers, frontend and monitoring
```

Then open http://localhost:3000 for the app and http://localhost:3001 for the Grafana dashboard. With Docker, add `ENGINE=docker` to every `make` command.

Without spending credits, with more workers, and a load test:

```sh
make up FAKE_APIS=true RESEARCH_CONCURRENCY=16 TTS_CONCURRENCY=20   # run 7
uv run python scripts/load.py --briefings 100
```

`make up RESEARCH=2 MAILER=2` sets the processes per worker. With the real Gnani API, keep one TTS process and `TTS_CONCURRENCY` under 20. `make` lists every target, including running each service on the host (`make db mq storage migrate`, then `make run-api`, `make run-scheduler`, `make run-research`, ...).

**Deployment:** a GCP e2-medium VM (asia-south1) runs the same compose file with Caddy in front for HTTPS (`COMPOSE_PROFILES=public`, a free `<ip>.sslip.io` domain). Deploying is `git pull && make up ENGINE=docker` on the VM. The whole stack idles at about 1.2 GB of RAM (measured on a laptop).

## Tests

```sh
make test    # 63 tests: 31 unit, 23 API and 9 worker tests, the last two against a separate test database
make lint    # ruff
make eval    # scores the scripts, see Script quality (real LLM calls; run make eval-articles once first)
```

The API tests cover sign-up, sign-in and sign-out, both quotas, episodes newest first, and that another user gets 404 for your briefing, its episodes, an episode and delete. They also check that a crash returns a clean error, that failed requests are counted, and that the audio can be fetched in parts, which is how the player jumps to a position. The unit tests run both agents with a scripted LLM: the search and rewrite limits hold, and a bad script gets one rewrite. The worker tests run each handler with the fakes: a redelivered message isn't paid for twice, a failure is saved on the episode, an email goes out once. CI (GitHub Actions) runs lint, the migrations on an empty database with `alembic check` against the models, the tests against a Postgres service, and the frontend build.

## Next steps

- **Share episodes between users.** Match a new briefing to a topic that already exists, by meaning, when it is added (pgvector in the same Postgres is enough at this size). Each topic then gets one episode a day, whoever listens, with no extra search, LLM or TTS call, so the cost grows with the number of topics instead of users. A podcast made just for one person could be a paid tier.
- **Pause briefings nobody plays.** An episode costs the same whether or not someone listens. After 3 unplayed ones, stop and email the owner to ask if they still want it. This needs a record of when an episode is played.
- **Language selection.** A language per briefing, so an episode can be in Hindi or another Indian language. Gnani's TTS already takes a language code (we send `en-IN`), and the writer's prompt now asks for English, so the language would go from the briefing into both. The voice and the prompt would need checking per language.
- **Plan the script story by story.** Write one paragraph per chosen story and join them, so the length is set in code instead of left to the model.
- **More from the eval.** Compare Evon with Gemini, other search providers, and the agent's own queries with searching the topic as typed. The results above are 15 scripts on one day's news, so a bigger set comes first.
- **Failure tests.** Kill a worker mid-task, restart RabbitMQ and Postgres, stop the scheduler, and check that every briefing still gets one episode.
- **Delete the audio with the data.** Deleting a briefing deletes its episode rows, but their mp3s stay in the bucket. A daily cleanup job would delete objects whose episode no longer exists, which also covers account deletion once it is added (there is no delete-account endpoint yet).
- **Older audio.** Move episodes older than a few days to a smaller format or a colder storage class with an S3 lifecycle rule.
- **Alert on failed episodes.** An email when a message lands in `podcast.dead`, like the one for failed requests.
- **Serve the audio from storage.** Every play goes through the API and the frontend on one small VM. Signed links to S3 with a CDN in front would take that load off.
- **A real email service,** like Amazon SES, behind the same `EmailSender` interface.
- **Kubernetes with autoscaling.** One Deployment per service, with the research, TTS and mailer workers scaled on their queue's depth (KEDA's RabbitMQ scaler) instead of CPU, since a backlog is what shows a stage is short of workers. The TTS maximum stays at what Gnani's plan allows. Managed Postgres and S3, CI pushing images and rolling them out.

## Layout

```
podcast_agent/common/      shared by every service: database models and repositories, settings, enums, RabbitMQ helpers, schedule maths, S3 storage
podcast_agent/api/         FastAPI routes, auth, migrations, metrics
podcast_agent/scheduler/   queues due briefings and emails, re-queues stuck episodes
podcast_agent/research/    handler, searcher and script writer interfaces, searchers/ (agent, Tavily, fake), writers/ (agent, fake), llm.py (Evon or Gemini)
podcast_agent/tts/         handler, script chunks, synthesizer interface, synthesizers/ (Gnani, fake)
podcast_agent/mailer/      handler, sender interface, senders/ (Gmail SMTP, fake)
podcast_agent/frontend/    Next.js app: app/ (pages), components/ (one folder per part), hooks/ (data loading), lib/
deploy/                    docker-compose.yml, Dockerfiles, Caddy, Prometheus and Grafana config
evals/                     scores the scripts (`make eval`)
scripts/                   load test and API smoke tests
tests/                     unit/, api/ and workers/
```

## A moonshot idea: reuse research and audio story by story

The next step above reuses a whole episode when two topics match. This goes further. Store what Tavily returns as stories, each with its text, its script paragraph and its mp3 chunk, and embed them by topic. For a new briefing, search the stories already made for that day and reuse the ones that fit. Only the missing stories are researched, written and voiced, and the episode is stitched together from old and new chunks, which works because mp3 chunks join by appending bytes.

TTS is billed per character, so every reused chunk is voice that isn't paid for again, and fewer searches and LLM calls are needed too. How much it saves depends on how often users ask about the same news, which needs real usage to measure. It is also the hardest part to get right: matching stories to topics well enough, and keeping the joins between chunks smooth (the greeting and the links between stories would still be new for each listener).
