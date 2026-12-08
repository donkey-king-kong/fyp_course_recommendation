# Overview

This document is the short mental model for building the course recommendation system.

## What We Are Building

We are building a course recommendation system for NTU students.

At a high level, the system should:

- Show the student's course roadmap
- Store the student's profile
- Extract completed courses from a transcript
- Recommend suitable next courses
- Later improve recommendations using job market data and AI

## Simple Architecture

```mermaid
flowchart TB
    Student["Student"] --> Frontend["React Frontend"]
    Frontend --> Backend["FastAPI Backend"]

    Backend --> Profile["Student Profile"]
    Backend --> Transcript["Transcript Parser"]
    Backend --> Roadmap["Course Roadmap Data"]

    Transcript --> Completed["Completed Courses"]

    Profile --> Context["Student Context"]
    Completed --> Context
    Roadmap --> Context

    Context --> Recommendation["Recommendation Logic"]
    Recommendation --> Result["Recommended Next Courses"]
    Result --> Frontend

    Tools["Tools"] -. later .-> Recommendation
```

## Key Idea

The roadmap, completed courses, student profile, and chat recommendation are not isolated features.

They connect through `Student Context`.

`Student Context` includes:

- Degree
- Cohort
- Specialisation
- Completed courses
- Available courses
- Prerequisites
- Career goal or chat query

The `Transcript Parser` is a tool. It reads the transcript and outputs `Completed Courses`.

The `Completed Courses` then become part of `Student Context`.

`Tools` stands for helpers. Job-market data and LLM response generation for the explanation chat exist; course graph search and semantic search are future options.

The recommendation logic should eventually use this context to answer:

```text
Given what this student has completed and what they want to become,
what courses should they take next?
```

## Simple Sequence Diagram

```mermaid
sequenceDiagram
    participant Student
    participant Frontend
    participant Backend
    participant Context as Student Context
    participant Recommender as Recommendation Logic

    Student->>Frontend: Enters profile, uploads transcript, asks for advice
    Frontend->>Backend: Sends profile, transcript, or chat request
    Backend->>Context: Builds student context
    Context->>Recommender: Provides profile, completed courses, roadmap, and goal
    Recommender-->>Backend: Returns recommended next courses
    Backend-->>Frontend: Sends JSON response
    Frontend-->>Student: Shows roadmap or recommendation
```

## Job Market Data Flow

Job postings are collected offline once a month, never while a student waits. The backend only reads stored results. Dotted lines are optional LLM helpers; none of them sets scores or ranking.

```mermaid
flowchart TB
    subgraph Offline["Offline, monthly, started by hand"]
        Indeed["Indeed Singapore"] --> Collector["Job collector<br/>scraper/jobs (Python 3.13, JobSpy)"]
        Collector --> Raw["Raw postings<br/>data/raw (local, git-ignored)"]
        Raw --> Loader["Loader<br/>skill extraction + aggregation"]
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

## Implementation Order

This file only explains the architecture and request flow.

For rebuild phases, milestones, and coding rules, follow `AGENTS.md`.
