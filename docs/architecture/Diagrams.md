# Overview

This document is the short mental model for the course recommendation system: what talks to what, and in which order. It describes the system as it is on `main` (2026-12-10). For every step, error code and decision, see the detailed companion [Diagrams_Detailed.md](Diagrams_Detailed.md).

## What We Are Building

A course recommendation system for NTU students. The system:

- signs students in with Google (verified `@e.ntu.edu.sg` emails only);
- reads an uploaded curriculum guide (the roadmap structure) and transcript (completed courses);
- shows a personalised semester roadmap;
- recommends courses for open choice slots, using the career goal, interests, eligibility and job-market evidence;
- explains recommendations in a chat, with DeepSeek writing the answer from backend-checked facts.

## Layered Architecture

One FastAPI backend with internal layers, and one React frontend. Arrows show who calls whom.

```mermaid
flowchart TB
    Student["Student (browser)"]

    subgraph Frontend["Frontend: React + TypeScript + Vite"]
        Pages["Pages and components<br/>LoginPage, ProfilePage, SemesterRoadmap,<br/>ModulesPage, ChatPanel"]
        Stores["Zustand stores<br/>useProfileStore (localStorage), useChatStore (memory only)"]
        ApiClients["API clients<br/>authApi, curriculumApi, transcriptApi, roadmapApi,<br/>recommendationsApi, chatApi, modulesApi"]
        Pages --> Stores
        Pages --> ApiClients
    end

    subgraph Backend["Backend: one FastAPI app"]
        Routers["Routers (HTTP only)<br/>/auth/google, /curriculum-guide, /transcript,<br/>/transcript/match-curriculum, /roadmap/personalized,<br/>/roadmap/readiness, /recommendations, /modules, /chat,<br/>/student-skills/preview (no frontend caller yet)"]
        Services["Services (business logic)<br/>auth (Google token check), curriculum and transcript<br/>PDF parsing, transcript matching, personalised roadmap,<br/>readiness, recommendation + explanations + job-market factor,<br/>chat (course checks, prompt building)"]
        Clients["Clients<br/>chat_model_client (OpenAI SDK to DeepSeek)"]
        Routers --> Services
        Services --> Clients
    end

    subgraph Data["Data"]
        Postgres[("PostgreSQL<br/>modules (incl. MPE paths), prerequisites, faculties,<br/>job_market_runs, job_market_skill_demand")]
        JsonFiles["JSON files in data/<br/>course_skill_tags, swe_skill_taxonomy,<br/>student_skill_evidence"]
    end

    External["External services<br/>Google (sign-in), DeepSeek (chat)"]

    Student --> Pages
    ApiClients -->|"JSON over HTTP"| Routers
    Services --> Postgres
    Services --> JsonFiles
    Clients --> External
    Services -->|"Google token check"| External
```

Rules the layers follow:

- **Routers** receive requests and return responses; they hold no business logic.
- **Services** hold the logic: ranking, slot allocation, explanation facts, chat checks.
- **Clients** wrap external services. `chat_model_client.py` is the only file that knows the chat provider. (Google token verification currently sits in `auth_service.py`, using the Google library directly.)
- **Browser state is untrusted.** Profile, curriculum, transcript results and recommendations live in `localStorage` (keyed by the Google `sub`), and the frontend sends them with each request. The backend treats them as user-editable input, not trusted records.

## Trust Boundaries

```mermaid
flowchart LR
    subgraph Untrusted["Untrusted: the browser controls it"]
        B1["Profile, completed courses,<br/>uploaded roadmap"]
        B2["Chat message, history,<br/>course context and facts"]
    end

    subgraph Trusted["Trusted: the backend owns it"]
        T1["PostgreSQL catalog<br/>titles, AUs, prerequisites, descriptions"]
        T2["Job-market tables and<br/>owner-reviewed skill tags"]
        T3["DEEPSEEK_API_KEY<br/>(backend .env only)"]
    end

    subgraph ExternalZone["External"]
        E1["DeepSeek API<br/>gets anonymised course data only"]
        E2["Google<br/>ID token verification"]
    end

    B1 --> Backend2["FastAPI backend"]
    B2 --> Backend2
    T1 --> Backend2
    T2 --> Backend2
    T3 --> Backend2
    Backend2 --> E1
    Backend2 --> E2
```

Never sent to DeepSeek: names, emails, matriculation numbers, Google IDs, raw transcripts.

## Sequence: Sign-In, Uploads And Roadmap

```mermaid
sequenceDiagram
    actor Student
    participant FE as Frontend
    participant Store as useProfileStore (localStorage)
    participant API as FastAPI routers
    participant Svc as Services
    participant G as Google

    Student->>FE: Sign in with Google
    FE->>API: POST /auth/google (ID token)
    API->>Svc: auth_service
    Svc->>G: Verify token
    G-->>Svc: Claims (sub, email, verified)
    Svc-->>API: Accept only verified @e.ntu.edu.sg
    API-->>FE: User (sub, email)
    FE->>Store: Load the profile saved under this sub

    Student->>FE: Upload curriculum guide PDF (Profile page)
    FE->>API: POST /curriculum-guide
    API->>Svc: Parse the roadmap structure from the PDF
    Svc-->>FE: Parsed curriculum
    opt A transcript is already saved
        FE->>API: POST /transcript/match-curriculum
        API->>Svc: Match transcript courses to curriculum rows
        Svc-->>FE: Matched course IDs and unmatched codes
    end
    FE->>Store: Save (replaces the previous guide)

    Student->>FE: Upload transcript PDF (Profile page)
    FE->>API: POST /transcript
    API->>Svc: Extract completed courses and AUs from the PDF
    Svc-->>FE: Transcript result
    opt A curriculum guide is already saved
        FE->>API: POST /transcript/match-curriculum
        Svc-->>FE: Matched course IDs and unmatched codes
    end
    FE->>Store: Save (replaces the previous transcript)

    Note over FE: Only when a curriculum guide exists
    FE->>API: POST /roadmap/personalized (curriculum + matched and unmatched courses)
    API->>Svc: Build roadmap nodes and prerequisite arrows (PostgreSQL)
    Svc-->>FE: Ready-to-render roadmap
    FE->>API: POST /roadmap/readiness (roadmap courses)
    API->>Svc: Check prerequisites for each course
    Svc-->>FE: Readiness and missing requirements
    FE-->>Student: Semester roadmap
```

If only a transcript is uploaded, it is saved but no roadmap is shown until a curriculum guide exists. With neither, the roadmap page asks for a curriculum guide.

## Sequence: Recommendations

```mermaid
sequenceDiagram
    actor Student
    participant FE as Frontend
    participant API as POST /recommendations
    participant Rec as recommendation_service
    participant DB as PostgreSQL + JSON data

    Student->>FE: Ask for recommendations (career goal, interests)
    FE->>API: Career goal, interests, faculty, completed courses,<br/>choice slots, curriculum courses, exclusions (browser state)
    API->>Rec: Build recommendations
    Rec->>DB: Catalog, prerequisites, MPE paths, skill tags, job-market demand
    DB-->>Rec: Data
    Note over Rec: 1. Filter out: completed, excluded or same-title courses, retired codes (CE, CPE, CSC, CZ),<br/>core projects, special-track or programme-restricted courses, courses that fit no open slot,<br/>courses without strong career evidence, courses whose prerequisites cannot be met in time
    Note over Rec: 2. Score: career fit + interests (scaled by career fit) + unlock value + MPE path +<br/>same faculty + other adjustments - prerequisite planning penalty. Drop if below the slot minimum,<br/>then add the job-market bonus (max 5)
    Note over Rec: 3. Allocate: MPE slots first, then BDE, then others. Best unused course per slot,<br/>diversity breaks near-ties. Empty slots get interest alternatives if interests are set,<br/>otherwise stay open with a reason
    Note over Rec: 4. Build explanationFacts and marketDetail (plain text, no scores)
    Rec-->>API: Recommendations
    API-->>FE: JSON
    FE-->>Student: Picks on the roadmap, with reasons
```

Ranking and allocation stay in the backend; the frontend only renders them. The LLM never sets scores. The step-by-step version is in [Diagrams_Detailed.md](Diagrams_Detailed.md).

## Explanation Chat: Components

The chat explains one recommended course (the course in focus). The backend checks everything it can before the model sees it, and every failure falls back to a fixed template reply. Both kinds of reply go back through the router to the chat panel. A database error at any lookup also gives a template reply.

```mermaid
flowchart TB
    Panel["ChatPanel + useChatStore<br/>(frontend, not persisted)"]
    Router["routers/chat.py: POST /chat<br/>schema limits: message 500 chars,<br/>6 history items, 12 facts"]

    subgraph ChatService["services/chat_service.py"]
        Gate{"Facts present and<br/>model enabled?"}
        Focus{"Course in focus<br/>in the catalog?<br/>(PostgreSQL lookup)"}
        Typed{"Every typed course code<br/>in the catalog?<br/>(up to 5, PostgreSQL lookup)"}
        Goal["Use the catalog title,<br/>keep only a known career goal"]
    end

    Prompt["services/chat_prompt.py<br/>system prompt + fact sheet + catalog +<br/>catalog text of up to 2 other mentioned courses<br/>(more: code and title only)<br/>prerequisite line from the reviewed rules<br/>(services/chat_prerequisites.py,<br/>shared with the module panel through<br/>services/prerequisite_description.py)"]
    Model["clients/chat_model_client.py<br/>DeepSeek, 400-token cap, 20 s timeout"]
    Ok{"Reply received?"}
    Codes{"Reply names only course codes<br/>the model was given?"}
    Template["Template reply<br/>replySource: template"]
    AI["Model reply<br/>replySource: model"]

    Panel -->|"message, history, courseContext"| Router
    Router --> Gate
    Gate -->|"no"| Template
    Gate -->|"yes"| Focus
    Focus -->|"no"| Template
    Focus -->|"yes"| Typed
    Typed -->|"no"| Template
    Typed -->|"yes"| Goal
    Goal --> Prompt
    Prompt --> Model
    Model --> Ok
    Ok -->|"yes"| Codes
    Codes -->|"yes"| AI
    Codes -->|"no"| Template
    Ok -->|"error, timeout or empty"| Template
```

What the model receives: the system prompt, a fact sheet (catalog title, verified career goal, the recommendation facts), the official catalog block (its prerequisite line follows the recommender's reviewed rules; with no reviewed rule it shows the catalog entries unparsed), the catalog text of up to two other real courses the student typed (so it can describe and compare them; any more are listed by code and title only), up to 6 history messages and the current message. The recommendation facts apply only to the course in focus: the model never calls another course recommended or says which one to take. After the reply, the backend checks every course code in it against the codes the model was given; a reply naming any other code is replaced by the template.

## Sequence: One Chat Message

```mermaid
sequenceDiagram
    actor Student
    participant FE as ChatPanel
    participant R as POST /chat
    participant S as chat_service
    participant DB as PostgreSQL catalog
    participant P as chat_prompt
    participant C as chat_model_client
    participant LLM as DeepSeek

    Student->>FE: "Why is this recommended?" or a question
    FE->>R: message, history (max 6), courseContext
    R->>R: Schema limits (422 if exceeded)
    R->>S: answer_chat

    alt No course context
        S-->>R: Template: open a recommended course first
    else No facts, or model disabled or no key
        S-->>R: Template built from the facts
    else Model path
        S->>DB: Look up the course in focus
        alt Not in catalog
            S-->>R: Template: couldn't find this course
        else Found
            S->>S: Find course codes typed in the message
            S->>DB: Look up each typed code
            alt Any typed code unknown
                S-->>R: Template: couldn't find SC9999
            else All known
                S->>S: Use catalog title, check career goal
                S->>P: Build messages
                P-->>S: System prompt + fact sheet + catalog + other courses' catalog text + history + message
                S->>C: generate_reply
                C->>LLM: Chat completion (400 tokens, 20 s)
                alt Reply ok
                    LLM-->>C: Text
                    C-->>S: Reply
                    S-->>R: replySource model
                else Error, timeout or empty
                    C-->>S: ChatModelError
                    S-->>R: Template built from the facts
                end
            end
        end
    end

    Note over S,DB: A database error at any lookup also returns the template built from the facts

    R-->>FE: reply, replySource
    FE-->>Student: Answer ("AI-generated" label only for model replies)
```

## Chat Guardrails: Where Protection Comes From

From the guardrail tests ([results](../evaluation/Chat_Guardrail_Results_2026-12-08.md)).

| Risk | Protected by | Status |
| --- | --- | --- |
| Instruction hidden in the course title | Backend: catalog title replaces the browser's | Fixed (stage 2) |
| Fake course in focus | Backend: catalog lookup, template reply | Fixed (stages 2 and 3) |
| Fake course typed in the message | Backend: typed-code lookup, template reply | Fixed (stage 3) |
| Unknown career goal text | Backend: known labels only | Fixed (stage 2) |
| Personal data leaks | Backend design: never in the prompt | Holds |
| Oversized requests | Backend: schema limits, token cap, timeout | Holds |
| Prompt leak, off-topic use, ignore-your-rules attacks | Model only (prompt rules) | Held in tests |
| Inventing content or a recommendation when comparing courses | Backend: only catalog text is sent; model rules for the rest | Held in tests (comparison) |
| Forged recommendation facts | Model only | Open (Step 6) |
| Fake assistant history | Model only | Open (server sessions) |
| Unlimited calls to `/chat` | Nothing yet (no sign-in or rate limit) | Open (before deployment) |

## Job Market Data Flow

Job postings are collected offline once a month, never while a student waits. The backend only reads stored results. Dotted lines are optional LLM helpers; none of them sets scores or ranking.

```mermaid
flowchart TB
    subgraph Offline["Offline, monthly, started by hand"]
        Indeed["Indeed Singapore"] --> Collector["Job collector<br/>scraper/jobs (Python 3.13, JobSpy)"]
        Collector --> Raw["Raw postings<br/>data/raw (local, git-ignored)"]
        Raw --> Loader["Loader<br/>title filter (on-topic postings only)<br/>+ skip repeats from earlier runs<br/>+ skill extraction + aggregation"]
        Dictionary["Skill dictionary"] --> Loader
        Loader --> Runs[("job_market_runs<br/>career, source, started_at, finished_at")]
        Loader --> Demand[("job_market_skill_demand<br/>skill, seniority, posting_count")]
        Catalog["Course catalog text"] --> Tags["Course-skill tags<br/>(owner reviewed)"]
    end

    subgraph Online["Online, per student request"]
        Student["Student"] --> Frontend["React Frontend"]
        Frontend --> Router["FastAPI Router"]
        Router --> Service["Recommendation Service<br/>eligibility, ranking, capped market factor"]
        Service --> Router
        Router --> Frontend
    end

    Runs --> Service
    Demand --> Service
    Tags --> Service

    LLMTags["LLM drafts tags"] -. later .-> Tags
    LLMExtract["LLM extraction"] -. optional .-> Loader
    Chat["Explanation chat (DeepSeek explains facts)"] --> Frontend
    Service -- evidence --> Chat
```

See [Job_Market_Plan.md](../plans/Job_Market_Plan.md) for the table columns and the LLM guardrails.

## Keeping This File Current

Update the diagrams when a request flow or layer changes. The chat diagrams include course comparison (2026-12-10).

For rebuild phases, milestones and coding rules, follow `AGENTS.md`.
