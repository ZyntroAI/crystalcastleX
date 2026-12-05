# 🏰 Crystal Castle X — System Architecture

> **Last Updated:** 2026-12-05
> **Version:** 1.0

---

## 🔄 System Overview

```mermaid
flowchart TB
    subgraph "🌐 Client Layer — Frontend"
        Dashboard[Dashboard UI<br/>crystalcastle-dashboard]
        LogsPage[Logs Page]
        Workspace[Working Space]
        AuthUI[Login / Auth UI]
    end

    subgraph "⚡ Edge & API Layer"
        Vercel[Vercel / Edge Runtime]
        Netlify[Netlify Functions]
        APIRoutes[API Routes<br/>/api/*]
    end

    subgraph "🤖 Application Layer — Backend"
        AgentHub[Agent Hub<br/>Multi-LLM Orchestrator]
        CronService[Cron Scheduler<br/>Go + robfig/cron]
        KnowledgeBase[Knowledge Base<br/>MCP & AI Tools Catalog]
        Scripts[Utility Scripts]
    end

    subgraph "🗄️ Data & Services Layer"
        Supabase[(Supabase)]
        Postgres[(PostgreSQL)]
        Storage[(File Storage)]
        VectorDB[(PGVector)]
    end

    subgraph "🧠 External AI Services"
        Groq[Groq API]
        Claude[Claude API]
        OtherLLM[Other LLM APIs]
    end

    %% Client → Edge
    Dashboard -->|HTTP/HTTPS| Vercel
    LogsPage --> Vercel
    Workspace --> Vercel
    AuthUI --> Vercel

    %% Edge → API
    Vercel --> APIRoutes
    Vercel --> Netlify

    %% API → Backend
    APIRoutes --> AgentHub
    APIRoutes --> CronService
    APIRoutes --> KnowledgeBase
    Netlify --> AgentHub

    %% Backend → Data
    AgentHub --> Supabase
    CronService --> Supabase
    CronService -.->|Fallback| Storage
    KnowledgeBase --> Supabase
    Supabase --> Postgres
    Postgres --> VectorDB

    %% Backend → External AI
    AgentHub -->|LLM Inference| Groq
    AgentHub -->|Skill Execution| Claude
    AgentHub --> OtherLLM

    %% Auth Flow
    Supabase -->|JWT Auth| AuthUI
