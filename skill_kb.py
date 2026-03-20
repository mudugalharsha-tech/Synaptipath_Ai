"""
app/engines/skill_kb.py
Universal Skill Knowledge Base — 60+ skills across Tech, Business, Operations.

Each entry contains:
  cat        – category tag
  deps       – prerequisite skills (used to build dependency graph)
  times      – estimated weeks per proficiency level
  tasks      – capstone project per level
  aliases    – surface forms that map to this canonical name
  keywords   – context words that boost detection confidence
"""

from __future__ import annotations

# ──────────────────────────────────────────────────────────────────────────────
# CANONICAL SKILL REGISTRY
# ──────────────────────────────────────────────────────────────────────────────
SKILLS: dict[str, dict] = {

    # ── LANGUAGES ────────────────────────────────────────────────────────────
    "python": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Build a CLI task manager with file I/O and argparse",
            "Intermediate": "Create a production REST API with FastAPI, async DB, and JWT auth",
            "Advanced": "Build an ML data pipeline with pandas, sklearn, and a containerised deployment",
        },
        "aliases": ["python3", "py", "python 3"],
        "keywords": ["scripting", "automation", "data", "backend"],
    },
    "javascript": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 4, "Intermediate": 3, "Advanced": 2},
        "tasks": {
            "Beginner": "Build an interactive to-do app with DOM manipulation and localStorage",
            "Intermediate": "Create an async weather app using Fetch API, Promises, and error handling",
            "Advanced": "Build a Node.js microservice with event-driven architecture and message queues",
        },
        "aliases": ["js", "javascript es6", "vanilla js", "es6", "es2015"],
        "keywords": ["frontend", "browser", "node", "script"],
    },
    "typescript": {
        "cat": "language",
        "deps": ["javascript"],
        "times": {"Beginner": 2, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Convert an existing JS project to TypeScript with strict mode",
            "Intermediate": "Build a typed REST API client with interfaces, generics, and utility types",
            "Advanced": "Design a fully typed generic utility library with conditional types and decorators",
        },
        "aliases": ["ts", "typescript 4", "typescript 5"],
        "keywords": ["typed", "static typing", "type-safe"],
    },
    "java": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 4, "Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Beginner": "Build a console banking app using OOP, inheritance, and interfaces",
            "Intermediate": "Build a Spring Boot REST API with JPA, Hibernate, and validation",
            "Advanced": "Design event-driven microservices with Kafka, Spring Cloud, and circuit breakers",
        },
        "aliases": ["java 11", "java 17", "java 21", "java8"],
        "keywords": ["jvm", "oop", "enterprise", "spring"],
    },
    "c++": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 4, "Intermediate": 4, "Advanced": 4},
        "tasks": {
            "Beginner": "Implement a linked list and binary search tree from scratch",
            "Intermediate": "Build a multi-threaded HTTP server using POSIX sockets",
            "Advanced": "Design a lock-free concurrent data structure with memory ordering guarantees",
        },
        "aliases": ["cpp", "c plus plus", "c/c++"],
        "keywords": ["systems", "performance", "embedded", "game"],
    },
    "rust": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 4, "Intermediate": 4, "Advanced": 3},
        "tasks": {
            "Beginner": "Build a command-line JSON formatter using serde",
            "Intermediate": "Write an async TCP proxy using Tokio and trait objects",
            "Advanced": "Build a lock-free ring buffer and benchmark it against alternatives",
        },
        "aliases": ["rust lang", "rustlang"],
        "keywords": ["memory safety", "zero-cost", "systems"],
    },
    "go": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Build a CLI todo app using goroutines and channels",
            "Intermediate": "Create a concurrent REST API with Gin, middleware, and PostgreSQL",
            "Advanced": "Design a distributed key-value store with Raft consensus",
        },
        "aliases": ["golang", "go lang"],
        "keywords": ["concurrent", "microservices", "cloud native"],
    },
    "ruby": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a Sinatra CRUD API with SQLite",
            "Intermediate": "Build a Rails app with authentication, mailers, and background jobs",
        },
        "aliases": ["ruby on rails", "rails", "ror"],
        "keywords": ["rails", "sinatra", "gem", "activerecord"],
    },
    "sql": {
        "cat": "language",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Write CRUD operations and JOIN queries for a blog database",
            "Intermediate": "Design a normalised schema with foreign keys, indexes, and complex joins",
            "Advanced": "Optimise slow queries using EXPLAIN ANALYSE, indexing strategy, and query rewriting",
        },
        "aliases": ["mysql", "sql server", "t-sql", "plsql", "pl/sql", "rdbms"],
        "keywords": ["database", "query", "relational", "data"],
    },

    # ── WEB FRAMEWORKS / FRONTEND ─────────────────────────────────────────────
    "html": {
        "cat": "web",
        "deps": [],
        "times": {"Beginner": 2, "Advanced": 1},
        "tasks": {
            "Beginner": "Build a personal portfolio page using semantic HTML5",
            "Advanced": "Build a fully accessible, WCAG-2.1 AA compliant webpage",
        },
        "aliases": ["html5", "html 5"],
        "keywords": ["markup", "web", "dom", "semantic"],
    },
    "css": {
        "cat": "web",
        "deps": ["html"],
        "times": {"Beginner": 2, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Style a responsive layout with Flexbox and media queries",
            "Intermediate": "Build a responsive component library using CSS Grid and custom properties",
            "Advanced": "Build a design token system, CSS architecture (ITCSS), and animation framework",
        },
        "aliases": ["css3", "scss", "sass", "less", "tailwind", "tailwindcss"],
        "keywords": ["styling", "responsive", "layout", "design"],
    },
    "react": {
        "cat": "framework",
        "deps": ["javascript", "html", "css"],
        "times": {"Beginner": 4, "Intermediate": 3, "Advanced": 2},
        "tasks": {
            "Beginner": "Build a to-do list SPA with useState, props, and conditional rendering",
            "Intermediate": "Build a dashboard SPA with React Router, useContext, and custom hooks",
            "Advanced": "Build a real-time dashboard with code splitting, React Query, and perf optimisation",
        },
        "aliases": ["reactjs", "react.js", "react js", "react 18", "react 19"],
        "keywords": ["component", "hooks", "state", "spa", "ui"],
    },
    "nextjs": {
        "cat": "framework",
        "deps": ["react"],
        "times": {"Beginner": 3, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a static blog with Next.js App Router, dynamic routes, and MDX",
            "Intermediate": "Build a full-stack SaaS app with server actions, auth, and Vercel deployment",
        },
        "aliases": ["next.js", "next js", "nextjs 13", "nextjs 14", "next 14"],
        "keywords": ["ssr", "static site", "app router", "vercel"],
    },
    "vue": {
        "cat": "framework",
        "deps": ["javascript"],
        "times": {"Beginner": 3, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a reactive to-do app with Vue 3 Composition API",
            "Intermediate": "Build an SPA with Pinia, Vue Router, and a UI component library",
        },
        "aliases": ["vuejs", "vue.js", "vue 3", "nuxt", "nuxtjs"],
        "keywords": ["reactivity", "composition api", "options api"],
    },
    "angular": {
        "cat": "framework",
        "deps": ["typescript"],
        "times": {"Beginner": 4, "Intermediate": 3},
        "tasks": {
            "Beginner": "Build a form-driven app with Angular reactive forms and HTTP client",
            "Intermediate": "Build an enterprise app with NgRx state management and lazy loading",
        },
        "aliases": ["angular 2+", "angular 17", "angularjs"],
        "keywords": ["rxjs", "ngrx", "di", "enterprise"],
    },

    # ── BACKEND FRAMEWORKS ────────────────────────────────────────────────────
    "nodejs": {
        "cat": "framework",
        "deps": ["javascript"],
        "times": {"Beginner": 3, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Build a REST API with Express.js and JSON file storage",
            "Intermediate": "Build a real-time chat app with Socket.io and MongoDB",
            "Advanced": "Design a microservice with RabbitMQ message queues and an API gateway",
        },
        "aliases": ["node", "node.js", "express", "expressjs", "express.js"],
        "keywords": ["server", "runtime", "npm", "backend"],
    },
    "fastapi": {
        "cat": "framework",
        "deps": ["python"],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a type-safe CRUD API with Pydantic models and SQLite",
            "Intermediate": "Add OAuth2, background tasks, WebSockets, and async PostgreSQL",
        },
        "aliases": ["fast api"],
        "keywords": ["async", "pydantic", "openapi", "swagger"],
    },
    "django": {
        "cat": "framework",
        "deps": ["python", "sql"],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Build a blog CMS with Django admin, models, and templates",
            "Intermediate": "Build a multi-tenant SaaS platform with DRF, Celery, and Redis",
        },
        "aliases": ["django rest framework", "drf", "django rest"],
        "keywords": ["orm", "mtv", "celery", "channels"],
    },
    "spring": {
        "cat": "framework",
        "deps": ["java"],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Build a CRUD REST API with Spring Boot and H2 in-memory DB",
            "Intermediate": "Add Spring Security, JPA relationships, custom queries, and caching",
        },
        "aliases": ["spring boot", "spring mvc", "spring framework"],
        "keywords": ["java", "enterprise", "autowire", "jpa"],
    },

    # ── DATABASES ─────────────────────────────────────────────────────────────
    "postgresql": {
        "cat": "database",
        "deps": ["sql"],
        "times": {"Beginner": 1, "Intermediate": 2},
        "tasks": {
            "Beginner": "Set up PostgreSQL, create normalised tables, and run complex queries",
            "Intermediate": "Implement full-text search, JSONB columns, window functions, and row-level security",
        },
        "aliases": ["postgres", "psql", "pg"],
        "keywords": ["relational", "acid", "transactions", "database"],
    },
    "mongodb": {
        "cat": "database",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a CRUD app with Mongoose schemas and validation",
            "Intermediate": "Design aggregation pipelines, Atlas search indexes, and change streams",
        },
        "aliases": ["mongo", "mongoose"],
        "keywords": ["nosql", "document", "bson", "atlas"],
    },
    "redis": {
        "cat": "database",
        "deps": [],
        "times": {"Beginner": 1, "Intermediate": 2},
        "tasks": {
            "Beginner": "Add Redis caching layer to an existing REST API",
            "Intermediate": "Build session management, rate limiting, and pub/sub notification system",
        },
        "aliases": ["redis cache", "elasticache"],
        "keywords": ["cache", "in-memory", "queue", "pub/sub"],
    },

    # ── CLOUD & DEVOPS ────────────────────────────────────────────────────────
    "aws": {
        "cat": "cloud",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Beginner": "Deploy a web app on EC2, host static assets on S3 with CloudFront CDN",
            "Intermediate": "Build a serverless API with Lambda, API Gateway, and DynamoDB",
            "Advanced": "Design a highly available, multi-AZ architecture with auto-scaling and IaC",
        },
        "aliases": ["amazon web services", "amazon aws", "ec2", "s3", "lambda"],
        "keywords": ["cloud", "serverless", "infrastructure", "devops"],
    },
    "gcp": {
        "cat": "cloud",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Deploy a containerised app to Google Cloud Run with Cloud Build CI/CD",
            "Intermediate": "Build a data pipeline with BigQuery, Pub/Sub, Dataflow, and Looker Studio",
        },
        "aliases": ["google cloud", "google cloud platform", "bigquery", "cloud run"],
        "keywords": ["gke", "firebase", "bigquery", "vertex ai"],
    },
    "azure": {
        "cat": "cloud",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Deploy an App Service, set up Azure DevOps pipeline, and use Azure Storage",
            "Intermediate": "Build microservices on AKS with Azure Service Bus and Key Vault",
        },
        "aliases": ["microsoft azure", "azure devops"],
        "keywords": ["aks", "azure functions", "logic apps"],
    },
    "docker": {
        "cat": "devops",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2, "Advanced": 2},
        "tasks": {
            "Beginner": "Containerise a Flask/Node app with a multi-stage Dockerfile",
            "Intermediate": "Build a multi-service app with Docker Compose, volumes, and health checks",
            "Advanced": "Optimise images for production, set up CI/CD pipeline with security scanning",
        },
        "aliases": ["containers", "containerisation", "containerization"],
        "keywords": ["container", "image", "compose", "devops"],
    },
    "kubernetes": {
        "cat": "devops",
        "deps": ["docker"],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Deploy a containerised app to a local k8s cluster with Services and Ingress",
            "Intermediate": "Configure HPA autoscaling, rolling updates, resource limits, and Helm charts",
        },
        "aliases": ["k8s", "k 8 s", "kubectl", "helm"],
        "keywords": ["orchestration", "pods", "cluster", "deployment"],
    },
    "devops": {
        "cat": "devops",
        "deps": ["docker"],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Set up a CI/CD pipeline with GitHub Actions including tests and deployment",
            "Intermediate": "Build a full GitOps workflow with ArgoCD, Kubernetes, and Infrastructure as Code",
        },
        "aliases": ["ci/cd", "ci cd", "cicd", "continuous integration", "continuous deployment"],
        "keywords": ["pipeline", "automation", "github actions", "jenkins"],
    },
    "git": {
        "cat": "tools",
        "deps": [],
        "times": {"Beginner": 1, "Intermediate": 1},
        "tasks": {
            "Beginner": "Master commit, branch, merge, and pull request workflows on GitHub",
            "Intermediate": "Manage complex rebases, cherry-pick, bisect, and monorepo workflows",
        },
        "aliases": ["github", "gitlab", "bitbucket", "version control", "vcs"],
        "keywords": ["version control", "branch", "merge", "commit"],
    },

    # ── AI / ML ───────────────────────────────────────────────────────────────
    "machine learning": {
        "cat": "ai",
        "deps": ["python"],
        "times": {"Beginner": 4, "Intermediate": 4, "Advanced": 4},
        "tasks": {
            "Beginner": "Train a spam classifier with scikit-learn, evaluate with ROC and confusion matrix",
            "Intermediate": "Build an end-to-end ML pipeline with feature engineering, cross-validation, and SHAP",
            "Advanced": "Deploy a model to production with monitoring, A/B testing, and model registry",
        },
        "aliases": ["ml", "machine-learning", "sklearn", "scikit-learn", "scikit learn"],
        "keywords": ["model", "training", "classification", "regression", "prediction"],
    },
    "deep learning": {
        "cat": "ai",
        "deps": ["machine learning"],
        "times": {"Intermediate": 4, "Advanced": 4},
        "tasks": {
            "Intermediate": "Build and train a CNN with PyTorch for image classification on CIFAR-10",
            "Advanced": "Fine-tune a pre-trained transformer model for a custom NLP task with PEFT",
        },
        "aliases": ["neural networks", "neural network", "dl", "pytorch", "tensorflow", "keras"],
        "keywords": ["cnn", "rnn", "transformer", "gpu", "training"],
    },
    "nlp": {
        "cat": "ai",
        "deps": ["python", "machine learning"],
        "times": {"Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Intermediate": "Build a text classification pipeline with spaCy, tokenisation, and entity recognition",
            "Advanced": "Fine-tune BERT/GPT for domain-specific text understanding and deploy via API",
        },
        "aliases": ["natural language processing", "text mining", "computational linguistics"],
        "keywords": ["text", "language", "sentiment", "bert", "gpt"],
    },
    "data science": {
        "cat": "ai",
        "deps": ["python", "sql"],
        "times": {"Beginner": 3, "Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Beginner": "Perform EDA on a public dataset with pandas, matplotlib, and seaborn",
            "Intermediate": "Build a full analytics pipeline from data ingestion to interactive dashboard",
            "Advanced": "Design and deploy a recommender system with feature store and real-time serving",
        },
        "aliases": ["data analysis", "analytics", "data analytics", "pandas", "numpy"],
        "keywords": ["analysis", "visualization", "statistics", "notebook", "jupyter"],
    },
    "llm": {
        "cat": "ai",
        "deps": ["python", "deep learning"],
        "times": {"Intermediate": 3, "Advanced": 4},
        "tasks": {
            "Intermediate": "Build a RAG chatbot with LangChain, vector store, and streaming responses",
            "Advanced": "Fine-tune an open-source LLM with LoRA/QLoRA and deploy with vLLM",
        },
        "aliases": ["large language models", "langchain", "llama", "rag", "generative ai", "genai", "gpt", "openai api"],
        "keywords": ["prompt engineering", "embeddings", "vector", "fine-tuning"],
    },

    # ── ARCHITECTURE ──────────────────────────────────────────────────────────
    "system design": {
        "cat": "architecture",
        "deps": [],
        "times": {"Beginner": 3, "Advanced": 3},
        "tasks": {
            "Beginner": "Design a URL shortener with scalability diagrams and trade-off analysis",
            "Advanced": "Design a distributed real-time messaging system like Slack at 10M users",
        },
        "aliases": ["systems design", "distributed systems", "architecture"],
        "keywords": ["scalability", "reliability", "trade-offs", "distributed"],
    },
    "microservices": {
        "cat": "architecture",
        "deps": ["docker"],
        "times": {"Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Intermediate": "Break a monolith into 3 microservices with an API gateway and service mesh",
            "Advanced": "Design a saga-based transaction pattern with event sourcing and CQRS",
        },
        "aliases": ["micro services", "service mesh", "api gateway"],
        "keywords": ["services", "decoupled", "event-driven", "api"],
    },
    "graphql": {
        "cat": "framework",
        "deps": ["javascript"],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a GraphQL API with Apollo Server and a React client",
            "Intermediate": "Add subscriptions, solve N+1 with DataLoader, and implement persisted queries",
        },
        "aliases": ["graph ql", "apollo", "apollo graphql"],
        "keywords": ["query", "schema", "resolver", "federation"],
    },

    # ── BUSINESS / SOFT SKILLS ────────────────────────────────────────────────
    "agile": {
        "cat": "methodology",
        "deps": [],
        "times": {"Beginner": 1, "Intermediate": 2},
        "tasks": {
            "Beginner": "Participate in sprint planning, standups, retrospectives, and backlog grooming",
            "Intermediate": "Lead a sprint as Scrum Master, write user stories, and run estimation sessions",
        },
        "aliases": ["scrum", "kanban", "jira", "sprint", "agile methodologies"],
        "keywords": ["scrum", "sprint", "backlog", "velocity", "retrospective"],
    },
    "project management": {
        "cat": "methodology",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Plan a 3-month project using Gantt charts, milestones, and risk registers",
            "Intermediate": "Manage a cross-functional team delivery with stakeholder reporting and budget tracking",
        },
        "aliases": ["pm", "pmp", "project manager", "delivery management"],
        "keywords": ["stakeholders", "milestones", "budget", "delivery"],
    },
    "communication": {
        "cat": "soft",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Write a technical blog post explaining a complex topic to a non-technical audience",
            "Intermediate": "Present a technical proposal to leadership and handle Q&A effectively",
        },
        "aliases": ["presentation", "public speaking", "stakeholder communication"],
        "keywords": ["written", "verbal", "presentation", "articulate"],
    },
    "leadership": {
        "cat": "soft",
        "deps": [],
        "times": {"Intermediate": 2, "Advanced": 3},
        "tasks": {
            "Intermediate": "Mentor 2 junior team members, run 1:1s, and drive a team improvement initiative",
            "Advanced": "Build a team hiring pipeline, set technical strategy, and manage cross-org dependencies",
        },
        "aliases": ["team lead", "tech lead", "engineering manager", "people management"],
        "keywords": ["mentoring", "strategy", "hiring", "vision"],
    },

    # ── ANALYTICS / BI ────────────────────────────────────────────────────────
    "tableau": {
        "cat": "bi",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build 3 interactive dashboards connecting to CSV and SQL data sources",
            "Intermediate": "Build a calculated field KPI dashboard with LOD expressions and server publishing",
        },
        "aliases": ["tableau desktop", "tableau server"],
        "keywords": ["dashboard", "visualization", "bi", "analytics"],
    },
    "power bi": {
        "cat": "bi",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 2},
        "tasks": {
            "Beginner": "Build a Power BI report with Power Query transformations and custom visuals",
            "Intermediate": "Model star-schema data with DAX measures and row-level security",
        },
        "aliases": ["powerbi", "power-bi", "microsoft power bi"],
        "keywords": ["dax", "power query", "report", "microsoft"],
    },
    "excel": {
        "cat": "tools",
        "deps": [],
        "times": {"Beginner": 1, "Intermediate": 1, "Advanced": 2},
        "tasks": {
            "Beginner": "Build a budget tracker with VLOOKUP, pivot tables, and conditional formatting",
            "Intermediate": "Automate monthly reports with Power Query and named ranges",
            "Advanced": "Build a financial model with complex array formulas, VBA macros, and dynamic charts",
        },
        "aliases": ["microsoft excel", "spreadsheet", "vba"],
        "keywords": ["formula", "pivot", "spreadsheet", "data"],
    },
    "marketing": {
        "cat": "business",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 3},
        "tasks": {
            "Beginner": "Create and run a paid social campaign: set goals, audience, copy, and measure ROAS",
            "Intermediate": "Build a full-funnel marketing strategy with attribution modelling and A/B testing",
        },
        "aliases": ["digital marketing", "seo", "sem", "content marketing", "social media marketing"],
        "keywords": ["campaign", "brand", "growth", "acquisition", "retention"],
    },
    "product management": {
        "cat": "business",
        "deps": [],
        "times": {"Beginner": 2, "Intermediate": 3},
        "tasks": {
            "Beginner": "Write a product requirements document (PRD) with user stories and acceptance criteria",
            "Intermediate": "Define a product roadmap, run discovery interviews, and prioritise with RICE scoring",
        },
        "aliases": ["product manager", "pm", "product owner", "po"],
        "keywords": ["roadmap", "discovery", "prioritisation", "metrics", "ux"],
    },
    "ux design": {
        "cat": "design",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Conduct 5 user interviews, build personas, and create a lo-fi wireframe in Figma",
            "Intermediate": "Design an end-to-end user flow with hi-fi prototypes, usability tests, and a design system",
        },
        "aliases": ["ux", "ui/ux", "user experience", "figma", "user research"],
        "keywords": ["wireframe", "prototype", "usability", "figma", "accessibility"],
    },
    "cybersecurity": {
        "cat": "security",
        "deps": [],
        "times": {"Beginner": 3, "Intermediate": 3, "Advanced": 3},
        "tasks": {
            "Beginner": "Set up a home lab: scan your own network with Nmap, identify open ports, fix misconfigs",
            "Intermediate": "Complete a CTF, exploit a DVWA instance, and document findings in a penetration test report",
            "Advanced": "Develop a threat model for a production system and implement a zero-trust network architecture",
        },
        "aliases": ["security", "infosec", "penetration testing", "pen testing", "ethical hacking", "soc"],
        "keywords": ["vulnerability", "threat", "compliance", "encryption", "siem"],
    },
    "blockchain": {
        "cat": "emerging",
        "deps": ["javascript"],
        "times": {"Beginner": 3, "Intermediate": 3},
        "tasks": {
            "Beginner": "Write and deploy an ERC-20 token smart contract using Solidity and Hardhat",
            "Intermediate": "Build a DeFi protocol with liquidity pools, on-chain governance, and audit mitigation",
        },
        "aliases": ["web3", "solidity", "ethereum", "smart contracts", "defi", "nft"],
        "keywords": ["decentralised", "smart contract", "wallet", "dao"],
    },
}

# ──────────────────────────────────────────────────────────────────────────────
# ALIAS INDEX: alias → canonical name (lower-cased)
# ──────────────────────────────────────────────────────────────────────────────
ALIAS_INDEX: dict[str, str] = {}
for _canonical, _data in SKILLS.items():
    ALIAS_INDEX[_canonical] = _canonical
    for _alias in _data.get("aliases", []):
        ALIAS_INDEX[_alias.lower()] = _canonical


# ──────────────────────────────────────────────────────────────────────────────
# SKILL EMBEDDING DESCRIPTIONS  (used by embedding-based matcher)
# Maps canonical name → short description for semantic similarity
# ──────────────────────────────────────────────────────────────────────────────
SKILL_DESCRIPTIONS: dict[str, str] = {
    k: f"{k} {' '.join(v.get('aliases', []))} {' '.join(v.get('keywords', []))}"
    for k, v in SKILLS.items()
}
