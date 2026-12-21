# Detailed Diagrams

The step-by-step companion to [Diagrams.md](Diagrams.md). Read the simple version first; this file shows every decision, file, constant and error code, as on `main` (2026-12-10). File paths are relative to the repository root. When code and this file disagree, the code wins; update this file.

## 1. Files By Layer

Which file calls which. Routers only handle HTTP; services hold the logic.

```mermaid
flowchart LR
    subgraph FE["Frontend (frontend/src)"]
        Login["LoginPage.tsx<br/>Google button (@react-oauth/google)"]
        Profile["ProfilePage.tsx<br/>career goal, interests, uploads"]
        Roadmap["SemesterRoadmap.tsx<br/>roadmap, recommendations, 'Why?' button"]
        Modules["ModulesPage.tsx<br/>catalog browser"]
        ChatPanel["ChatPanel.tsx"]
        App["App.tsx<br/>loads roadmap and recommendations"]
        ProfileStore["useProfileStore.ts<br/>localStorage, one profile per Google sub"]
        ChatStore["useChatStore.ts<br/>memory only"]
    end

    subgraph R["Routers (backend/routers)"]
        RAuth["auth.py<br/>POST /auth/google"]
        RCur["curriculum.py<br/>POST /curriculum-guide"]
        RTr["transcript.py<br/>POST /transcript<br/>POST /transcript/match-curriculum"]
        RRoad["roadmap.py<br/>POST /roadmap/personalized"]
        RReady["roadmap_readiness.py<br/>POST /roadmap/readiness"]
        RRec["recommendations.py<br/>POST /recommendations"]
        RMod["modules.py<br/>GET /modules, /modules/filters, /modules/{code}"]
        RChat["chat.py<br/>POST /chat"]
        RSkills["student_skills.py<br/>POST /student-skills/preview<br/>(no frontend caller yet)"]
        RFac["faculties.py<br/>GET and PATCH /faculties<br/>(admin, no frontend caller)"]
    end

    subgraph S["Services (backend/services)"]
        SAuth["auth_service.py"]
        SCur["curriculum_service.py<br/>PyMuPDF parsing"]
        STr["transcript_service.py<br/>PyMuPDF parsing"]
        SMatch["transcript_matching_service.py"]
        SRoad["personalized_roadmap_service.py"]
        SReady["roadmap_readiness_service.py"]
        SRec["recommendation_service.py"]
        SMap["career_skill_mappings.py"]
        SMarket["job_market_factor.py<br/>+ job_market_settings.py"]
        SExpl["recommendation_explanations.py"]
        SMod["module_service.py"]
        SChat["chat_service.py<br/>+ chat_course_codes.py"]
        SPrompt["chat_prompt.py"]
        SChatSet["chat_model_settings.py"]
        SSkills["student_skills_service.py"]
    end

    subgraph C["Clients (backend/clients)"]
        CChat["chat_model_client.py"]
    end

    Login --> ProfileStore
    Profile --> ProfileStore
    Roadmap --> ChatStore
    ChatPanel --> ChatStore
    Login -->|authApi| RAuth
    Profile -->|curriculumApi| RCur
    Profile -->|transcriptApi| RTr
    App -->|roadmapApi| RRoad
    Roadmap -->|roadmapReadinessApi| RReady
    App -->|recommendationsApi| RRec
    Modules -->|modulesApi| RMod
    Roadmap -->|modulesApi| RMod
    ChatStore -->|chatApi| RChat

    RAuth --> SAuth
    RCur --> SCur
    RTr --> STr
    RTr --> SMatch
    RRoad --> SRoad
    RReady --> SReady
    RRec --> SRec
    SRec --> SMap
    SRec --> SMarket
    SRec --> SExpl
    RMod --> SMod
    RChat --> SChat
    SChat --> SMod
    SChat --> SPrompt
    SChat --> SChatSet
    SChat --> CChat
    RSkills --> SSkills
```

Data each service reads: PostgreSQL (modules with MPE paths, prerequisites and unlocks, faculties, `job_market_runs`, `job_market_skill_demand`) through SQLAlchemy; `data/course_skill_tags.json` and `data/skills/swe_skill_taxonomy.json` (job-market factor); `data/student_skill_evidence.json` (student skills preview). `auth_service.py` calls Google through the `google-auth` library; `chat_model_client.py` calls DeepSeek through the `openai` SDK.

## 2. Sign-In

```mermaid
sequenceDiagram
    actor Student
    participant Login as LoginPage
    participant G as Google (browser widget)
    participant API as POST /auth/google
    participant Auth as auth_service
    participant GV as Google token check (google-auth)
    participant Store as useProfileStore

    Student->>Login: Click "Sign in with Google"
    Login->>G: GoogleLogin widget (VITE_GOOGLE_CLIENT_ID)
    G-->>Login: credential (Google ID token)
    alt No credential returned
        Login-->>Student: "Google did not return a sign-in token. Please try again."
    else Credential returned
        Login->>API: { credential }
        API->>Auth: authenticate_google_user
        alt GOOGLE_CLIENT_ID not set on the server
            Auth-->>API: AuthConfigError
            API-->>Login: 503 "Google sign-in is not configured on the server."
        else Token invalid or expired
            Auth->>GV: verify_oauth2_token
            GV-->>Auth: error
            API-->>Login: 401 "Google sign-in failed. Please try again."
        else Token valid
            Auth->>GV: verify_oauth2_token
            GV-->>Auth: claims (sub, email, email_verified, names)
            alt email_verified is not true, or email not ending @e.ntu.edu.sg
                API-->>Login: 403 "Please sign in with ... your NTU email (@e.ntu.edu.sg)."
            else Allowed
                API-->>Login: google_sub, email, names
                Login->>Store: loginWithGoogleAccount (profile keyed by google_sub)
                Store-->>Student: App opens with this account's saved profile
            end
        end
    end
```

The `hd` claim is not used. The Google `sub` is the identity key; it is separate from the matriculation number (`profile.studentId`) and the email. There is no server session yet: other endpoints do not check sign-in.

## 3. Curriculum Guide Upload

```mermaid
sequenceDiagram
    actor Student
    participant P as ProfilePage
    participant API as POST /curriculum-guide
    participant Cur as curriculum_service
    participant M as POST /transcript/match-curriculum
    participant Match as transcript_matching_service
    participant Store as useProfileStore

    Student->>P: Choose the curriculum guide PDF
    P->>API: multipart file (cancellable)
    alt File is not application/pdf
        API-->>P: 400 "Only PDF curriculum guides are supported."
    else File is empty
        API-->>P: 400 "Uploaded curriculum guide is empty."
    else PDF
        API->>Cur: extract_curriculum_guide (PyMuPDF)
        alt No rows could be parsed
            Cur-->>API: ValueError
            API-->>P: 422 "No curriculum guide rows could be parsed from this PDF."
        else Rows parsed
            Cur-->>P: Curriculum: major, cohort, semesters,<br/>course nodes, arrows, standing requirements
            opt A transcript is already saved
                P->>M: completed codes + transcript courses + curriculum courses
                M->>Match: exact course code first, then conservative title match
                Match-->>P: matched roadmap course IDs, unmatched codes
            end
            P->>Store: Save guide (replaces the previous one) and match result
        end
    end
```

## 4. Transcript Upload

```mermaid
sequenceDiagram
    actor Student
    participant P as ProfilePage
    participant API as POST /transcript
    participant Tr as transcript_service
    participant M as POST /transcript/match-curriculum
    participant Store as useProfileStore

    Student->>P: Choose the transcript PDF
    P->>API: multipart file (cancellable)
    alt File is not application/pdf
        API-->>P: 400 "Only PDF transcripts are supported."
    else File is empty
        API-->>P: 400 "Uploaded transcript is empty."
    else PDF
        API->>Tr: extract_completed_courses (PyMuPDF)
        Tr->>Tr: Parse rows from word positions
        opt No rows found
            Tr->>Tr: Fall back to line-based parsing
        end
        Tr->>Tr: Keep only rows with a completed grade, sum their AUs
        Tr-->>P: Completed courses, total AUs earned, unmatched codes
        opt A curriculum guide is already saved
            P->>M: Match against the curriculum
            M-->>P: matched roadmap course IDs, unmatched codes
        end
        P->>Store: Save transcript (replaces the previous one)
    end
```

The backend parses the PDF in memory and does not store it; only the parsed result is saved, in the browser. Transcript data is never sent to the chat model.

## 5. Roadmap Display

```mermaid
flowchart TB
    Start(["App renders the roadmap page"]) --> HasGuide{"Curriculum guide saved?"}
    HasGuide -->|"no"| Empty["Empty state: ask the student to upload a curriculum guide<br/>(a saved transcript is kept but not shown)"]
    HasGuide -->|"yes"| Build["POST /roadmap/personalized<br/>guide + matched transcript courses + unmatched codes"]
    Build --> BuildOk{"Response?"}
    BuildOk -->|"503 database unavailable<br/>or network error"| BuildErr["'Could not build your personalized roadmap.<br/>Make sure the backend is running.'"]
    BuildOk -->|"200"| Nodes["Roadmap nodes + prerequisite / unlock arrows"]
    Nodes --> Ready["POST /roadmap/readiness<br/>courses, completed course IDs,<br/>completed AUs from the transcript, standing requirements"]
    Ready --> Show["Semester roadmap with completed courses,<br/>readiness per course and open choice slots"]
```

Academic standing uses completed AUs from the transcript, not the self-declared year.

## 6. Recommendations: Request And Errors

```mermaid
sequenceDiagram
    actor Student
    participant App as App.tsx
    participant API as POST /recommendations
    participant Rec as recommend_courses
    participant DB as PostgreSQL

    Student->>App: Ask for recommendations
    App->>App: Clear old picks, show loading
    App->>API: careerGoal, preferredRecommendationTags, studentFaculty,<br/>completedCourseCodes, choiceSlotCodes, choiceSlots,<br/>curriculumCourses, excludedCourseCodes, excludedCourseTitles, limit
    API->>Rec: recommend_courses
    Rec->>DB: Queries (see section 7)
    alt Database error
        API-->>App: 503 database unavailable
        App-->>Student: "Could not load recommendations. Make sure the backend is running."
    else OK
        Rec-->>API: recommendations, openChoiceSlots, marketFactor
        API-->>App: JSON
        App-->>Student: Picks placed in their slots, open slots with their message
    end
```

## 7. Recommendations: The Pipeline

Every check in `recommend_courses`, in order. A "drop" removes that course for that slot only.

```mermaid
flowchart TB
    In(["Request"]) --> Goal{"Career goal supported?<br/>(after alias normalisation)"}
    Goal -->|"no"| EmptyResp["Return no recommendations"]
    Goal -->|"yes"| Market["Load the job-market factor (section 8)"]
    Market --> Slots{"Any usable choice slots<br/>(MPE level or BDE)?"}
    Slots -->|"no"| EmptyResp2["Return no recommendations,<br/>with the market status"]
    Slots -->|"yes"| Query["Database query: active faculties,<br/>fits a slot level, matches career keywords, tags or skills"]

    Query --> Loop["For each candidate course"]
    Loop --> F1{"Completed, excluded,<br/>or same title as one?"}
    F1 -->|"yes"| Drop1["drop"]
    F1 -->|"no"| F2{"Retired code prefix<br/>(CE, CPE, CSC, CZ)?"}
    F2 -->|"yes"| Drop1
    F2 -->|"no"| F3{"Core project, special-track only,<br/>or not open to the student's programme?"}
    F3 -->|"yes"| Drop1
    F3 -->|"no"| F4{"Fits at least one open slot?"}
    F4 -->|"no"| Drop1
    F4 -->|"yes"| F5{"Career evidence:<br/>not a weak specialised match,<br/>some career or MPE signal,<br/>and at least one strong skill link<br/>(a broad tag alone is not enough)"}
    F5 -->|"no"| Drop1
    F5 -->|"yes"| SlotLoop["For each slot the course fits"]

    SlotLoop --> F6{"Career-specific skip rules<br/>(AI/ML in BDE, Cloud/Platform)?"}
    F6 -->|"yes"| Drop2["drop for this slot"]
    F6 -->|"no"| F7{"Prerequisites: some branch is completed,<br/>already in the roadmap earlier,<br/>or can be planned in time?"}
    F7 -->|"no"| Drop2
    F7 -->|"yes"| F8{"Every planned prerequisite<br/>is itself recommendable?"}
    F8 -->|"no"| Drop2
    F8 -->|"yes"| Score["Score = career tag + career skill + current-semester bonus<br/>+ unlock value + interests (scaled by career fit)<br/>+ same faculty + MPE specialisation + profile adjustment<br/>- prerequisite planning penalty (minimum 1)"]
    Score --> F9{"Score at least the slot minimum?<br/>(BDE has a lower fallback minimum)"}
    F9 -->|"no"| Drop2
    F9 -->|"yes"| Bonus["Add the job-market bonus (0 to 5)<br/>after the gate, so it never rescues a weak course"]
    Bonus --> Facts["Build reason, explanationFacts, marketEvidence,<br/>marketDetail, planned prerequisite nodes"]
    Facts --> Pool["Candidate list for this slot"]

    Pool --> Assign["Pass 1, allocate: slots ordered MPE, then BDE, then others,<br/>earlier semesters first. Each slot takes its best course not<br/>already used (code or title). Among near-equal scores, diversity<br/>prefers new tags. BDE does not take a course an MPE slot still needs.<br/>Stop at the limit."]
    Assign --> Empty{"Slots still empty, interests set,<br/>and limit not reached?"}
    Empty -->|"yes"| Pass2["Pass 2, interest alternatives: courses matching the<br/>interests that fit the slot, with eligibility and prerequisite<br/>checks, career scores 0, labelled source 'interest'"]
    Empty -->|"no"| Artifacts
    Pass2 --> Artifacts["Add planned prerequisite nodes and arrows to the roadmap"]
    Artifacts --> Open["Remaining empty slots become open slots with a reason:<br/>'limit-reached' or 'no-supported-match'"]
    Open --> Out(["Response: recommendations, openChoiceSlots, marketFactor"])
```

Score breakdowns are returned in the API for evaluation but are not shown in the roadmap UI.

## 8. Job-Market Factor

How `load_market_factor` decides the bonus for one request. Constants are in `backend/services/job_market_settings.py`.

```mermaid
flowchart TB
    Start(["load_market_factor(career)"]) --> En{"JOB_MARKET_FACTOR_ENABLED<br/>is not 'false'?"}
    En -->|"no"| Disabled["status: disabled, every bonus 0"]
    En -->|"yes"| Career{"Career in<br/>JOB_MARKET_FACTOR_CAREERS?<br/>(today: Software Engineer and Data Engineer)"}
    Career -->|"no"| Disabled
    Career -->|"yes"| Runs{"Any successful run<br/>for this career?"}
    Runs -->|"no"| NoRun["status: no-run, every bonus 0"]
    Runs -->|"yes"| Recent{"Any run in the last 120 days?"}
    Recent -->|"no"| Stale["status: stale, every bonus 0"]
    Recent -->|"yes"| Pool["Pool up to 3 newest runs that share the newest<br/>stored version (dictionary + title filter, e.g. v1+t1)"]
    Pool --> Count["Read on-topic posting counts for the chosen<br/>seniority levels (today: non-senior)"]
    Count --> Enough{"At least 50 pooled postings?"}
    Enough -->|"no"| Insufficient["status: insufficient-postings, every bonus 0"]
    Enough -->|"yes"| Demand["Skill demand = posting share / 30%, capped at 1;<br/>skills in fewer than 5 postings count as no evidence"]
    Demand --> Course["Per course: group its approved skill tags into families,<br/>take the highest family demand (never added up)"]
    Course --> BonusOut["Bonus = demand x 5, rounded (0 to 5)<br/>status: applied"]
```

## 9. Chat: Frontend Part

```mermaid
sequenceDiagram
    actor Student
    participant Road as SemesterRoadmap
    participant Panel as ChatPanel
    participant Store as useChatStore
    participant API as chatApi (30 s timeout)

    alt Student presses "Why is this recommended?"
        Road->>Road: Build courseContext: code, title, career label,<br/>source, explanationFacts, marketDetail
        Road->>Store: askAboutCourse(context)
        Store->>Store: sendMessage("Why is SC3020 recommended for me?", context)
    else Student types a follow-up in the panel
        Panel->>Store: sendMessage(text)
        Store->>Store: Reuse the last courseContext
    end
    Store->>Store: Ignore if empty or already sending
    Store->>Store: History = last 6 non-error messages, each cut to 2000 chars
    Store->>Store: Show the student's message, set isSending
    Store->>API: POST /chat { message, courseContext, history }
    alt Reply received
        API-->>Store: reply, replySource
        Store-->>Panel: Assistant message ("AI-generated" caption if replySource is model)
    else Network error, non-200 status or 30 s timeout
        Store-->>Panel: "Could not reach the assistant. Make sure the backend is running."<br/>(marked as an error, left out of later history)
    end
    Store->>Store: isSending = false
```

Chat messages are not saved; they disappear on reload.

## 10. Chat: Backend Part

```mermaid
sequenceDiagram
    participant API as routers/chat.py
    participant S as chat_service.answer_chat
    participant CC as chat_course_codes
    participant DB as PostgreSQL catalog
    participant P as chat_prompt.build_messages
    participant C as chat_model_client
    participant LLM as DeepSeek

    API->>API: Pydantic checks: message 1-500 chars after trimming,<br/>history at most 6 items of 2000 chars,<br/>facts at most 12 of 300 chars. Otherwise 422.
    API->>S: answer_chat(request)

    alt courseContext missing
        S-->>API: template: "I can currently explain why a course is recommended..."
    else explanationFacts empty
        S-->>API: template: "I don't have the reasons for ... Please regenerate..."
    else CHAT_MODEL_ENABLED is false, or no DEEPSEEK_API_KEY
        S-->>API: template: the facts as bullet points
    else Model path
        S->>DB: Look up courseContext.courseCode
        alt Database error (here or below)
            S-->>API: template: the facts as bullet points
        else Course not in catalog
            S-->>API: template: "I couldn't find SC9999 in the NTU course catalog, so I can't explain it..."
        else Course found
            S->>CC: find_typed_course_codes(message)
            CC-->>S: Up to 5 codes, upper-cased, without the course in focus
            S->>DB: Look up each typed code
            alt Any typed code unknown
                S-->>API: template: "I couldn't find SC9999 in the NTU course catalog... I'm happy to talk about SC3020..."
            else All known
                S->>S: Replace title with the catalog title,<br/>keep careerGoal only if it is a known label or slug
                S->>P: context, history, message, catalog,<br/>other courses (first 2 with catalog text, rest code and title)
                P-->>S: messages
                Note over P: 1. system: rules (facts only, no guarantees, stay on topic,<br/>never reveal or translate instructions, compare other courses<br/>from their own catalog text only, never call them recommended<br/>or say which to take, plain text)<br/>2. user: fact sheet<br/>3. user: course catalog block (prerequisite line from the reviewed rules (else the catalog entries unparsed), description trimmed to 1500 chars)<br/>4. user: one catalog block per compared course (first 2 typed, description trimmed to 800 chars), if any<br/>5. user: further mentioned courses (code and title only), if any<br/>6. history, as user / assistant turns<br/>7. user: the current message
                S->>C: generate_reply(messages)
                C->>LLM: model from DEEPSEEK_MODEL (default deepseek-flash), max 400 tokens,<br/>temperature 0.3, 20 s timeout
                alt Text returned
                    LLM-->>C: reply
                    C-->>S: reply
                    S->>CC: find_unknown_course_codes(reply, messages)
                    alt Reply names a code the model was not given
                        S-->>API: template: the facts as bullet points
                    else Only given codes
                        S-->>API: replySource: model
                    end
                else API error, timeout or empty reply
                    C-->>S: ChatModelError
                    S-->>API: template: the facts as bullet points
                end
            end
        end
    end
    API-->>API: 200 { reply, replySource }
```

`/chat` only answers 200 or 422. Every failure after validation becomes a template reply, never an error.

## 11. Status Codes By Endpoint

| Endpoint | Success | Errors |
| --- | --- | --- |
| `POST /auth/google` | 200 user | 401 invalid token; 403 not a verified `@e.ntu.edu.sg` email; 503 `GOOGLE_CLIENT_ID` not set |
| `POST /curriculum-guide` | 200 curriculum | 400 not a PDF or empty; 422 no rows parsed |
| `POST /transcript` | 200 completed courses | 400 not a PDF or empty |
| `POST /transcript/match-curriculum` | 200 match result | 422 invalid body |
| `POST /roadmap/personalized` | 200 roadmap | 503 database unavailable |
| `POST /roadmap/readiness` | 200 readiness | 422 invalid body |
| `POST /recommendations` | 200 recommendations (may be empty, with open slots) | 503 database unavailable; 422 invalid body |
| `GET /modules`, `/modules/filters`, `/modules/{code}` | 200 | 404 unknown code; 503 database unavailable |
| `POST /chat` | 200 reply (model or template) | 422 invalid body |
| `POST /student-skills/preview` | 200 preview | 422 unsupported career or invalid body |

Every endpoint also returns 422 when the request body does not match its schema (FastAPI validation).

## 12. What Is Not Shown

- Exact score constants and per-career mapping weights (`career_skill_mappings.py`, top of `recommendation_service.py`).
- Curriculum and transcript parsing rules line by line (`curriculum_service.py`, `transcript_service.py`).
- Offline jobs: the job collector and loader (see the job-market flow in [Diagrams.md](Diagrams.md)) and the evaluation scripts in `scripts/`.
