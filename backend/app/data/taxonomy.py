"""Skill Taxonomy, Weighted Role Matrices, and Demo Personas for SkillBridge AI."""

from __future__ import annotations

from typing import Dict, List
from app.models import PersonaPreset, RoleDefinition, RoleId, RoleSkillRequirement


SKILL_TAXONOMY: Dict[str, Dict[str, object]] = {
    "python": {
        "name": "Python Engineering",
        "category": "Programming & Data",
        "aliases": ["python", "py", "python3", "pydantic", "fastapi", "pytest", "asyncio"],
        "keywords": ["python", "decorators", "generators", "type hints", "typing", "virtualenv", "pip", "pytest", "asyncio", "oop"],
        "concept_description": "Writing clean modular Python code, type annotations, virtual environments, unit testing with pytest, async I/O, and data structures.",
        "base_hours_per_10_gap": 6.0,
        "resources": [
            {"title": "Real Python — Typing, Iterators & Async Patterns", "type": "Guide", "url": "https://realpython.com/"},
            {"title": "Pytest Official Getting Started & Fixtures", "type": "Docs", "url": "https://docs.pytest.org/"},
        ],
        "milestone_project": "Build a typed CLI + pytest test suite with async HTTP retries and structured logging.",
    },
    "sql_databases": {
        "name": "SQL & Relational Modeling",
        "category": "Programming & Data",
        "aliases": ["sql", "postgresql", "postgres", "mysql", "sqlite", "rdbms", "tsql"],
        "keywords": ["sql", "joins", "window functions", "cte", "indexing", "query optimization", "postgresql", "schema", "normalization", "transactions"],
        "concept_description": "Designing normalized schemas, writing CTEs and window functions, tuning B-tree indexes, analyzing EXPLAIN plans, and ensuring ACID transactions.",
        "base_hours_per_10_gap": 7.0,
        "resources": [
            {"title": "PostgreSQL Tutorial — Window Functions & Indexing", "type": "Docs", "url": "https://www.postgresql.org/docs/current/tutorial.html"},
            {"title": "Use The Index, Luke — SQL Query Tuning", "type": "Guide", "url": "https://use-the-index-luke.com/"},
        ],
        "milestone_project": "Optimize a multi-million-row analytics query using composite indexes, CTEs, and EXPLAIN ANALYZE.",
    },
    "data_wrangling": {
        "name": "Data Wrangling & EDA",
        "category": "Programming & Data",
        "aliases": ["pandas", "numpy", "polars", "eda", "data cleaning", "etl"],
        "keywords": ["pandas", "numpy", "dataframe", "vectorization", "missing values", "feature engineering", "aggregation", "csv", "parquet", "eda"],
        "concept_description": "Cleaning messy datasets, vectorized transformations in NumPy and Pandas, handling missing data and outliers, and exploratory data analysis.",
        "base_hours_per_10_gap": 5.5,
        "resources": [
            {"title": "Pandas User Guide — Merge, GroupBy & Performance", "type": "Docs", "url": "https://pandas.pydata.org/docs/user_guide/"},
            {"title": "NumPy Broadcasting & Vectorization Reference", "type": "Docs", "url": "https://numpy.org/doc/stable/user/"},
        ],
        "milestone_project": "Build a reproducible EDA & cleaning pipeline converting raw event logs into analysis-ready Parquet tables.",
    },
    "statistics_experimentation": {
        "name": "Statistics & A/B Testing",
        "category": "AI & ML",
        "aliases": ["statistics", "a/b testing", "ab testing", "hypothesis testing", "probability"],
        "keywords": ["p-value", "confidence interval", "bayesian", "power analysis", "sample size", "distribution", "regression", "correlation", "variance", "bias"],
        "concept_description": "Applying probability distributions, hypothesis testing, statistical power, confidence intervals, A/B experimentation, and causal bias checks.",
        "base_hours_per_10_gap": 8.0,
        "resources": [
            {"title": "Seeing Theory — Visual Probability & Statistics", "type": "Interactive", "url": "https://seeing-theory.brown.edu/"},
            {"title": "Evan Miller — Sample Size & A/B Testing Calculators", "type": "Guide", "url": "https://www.evanmiller.org/ab-testing/"},
        ],
        "milestone_project": "Design and simulate a two-sided A/B experiment with power analysis, SRM check, and sequential stopping guardrails.",
    },
    "machine_learning": {
        "name": "Classical ML & Scikit-Learn",
        "category": "AI & ML",
        "aliases": ["scikit-learn", "sklearn", "xgboost", "lightgbm", "machine learning", "ml"],
        "keywords": ["cross-validation", "regularization", "gradient boosting", "random forest", "precision", "recall", "roc auc", "data leakage", "pipeline", "hyperparameter"],
        "concept_description": "Building supervised and unsupervised models in scikit-learn, preventing data leakage with Pipelines, cross-validation, and error analysis.",
        "base_hours_per_10_gap": 9.0,
        "resources": [
            {"title": "Scikit-Learn User Guide — Pipelines & Model Evaluation", "type": "Docs", "url": "https://scikit-learn.org/stable/user_guide.html"},
            {"title": "Google ML Crash Course — Generalization & Validation", "type": "Course", "url": "https://developers.google.com/machine-learning/crash-course"},
        ],
        "milestone_project": "Train a calibrated churn-prediction pipeline with leakage-free preprocessing, SHAP explanations, and PR-AUC benchmarking.",
    },
    "deep_learning": {
        "name": "Deep Learning & PyTorch",
        "category": "AI & ML",
        "aliases": ["pytorch", "tensorflow", "keras", "deep learning", "neural networks", "cnn", "transformer"],
        "keywords": ["pytorch", "autograd", "backpropagation", "batch norm", "dropout", "adamw", "mixed precision", "fine-tuning", "embeddings", "gpu"],
        "concept_description": "Implementing neural architectures in PyTorch, custom Dataset/DataLoader loops, regularization, gradient clipping, and transfer learning.",
        "base_hours_per_10_gap": 11.0,
        "resources": [
            {"title": "PyTorch Tutorials — Learn the Basics & Training Loops", "type": "Docs", "url": "https://pytorch.org/tutorials/"},
            {"title": "Andrej Karpathy — Neural Networks: Zero to Hero", "type": "Course", "url": "https://karpathy.ai/zero-to-hero.html"},
        ],
        "milestone_project": "Fine-tune a pretrained transformer encoder in PyTorch with mixed precision, LR warmup, and validation loss tracking.",
    },
    "llm_rag_systems": {
        "name": "LLM Systems, RAG & Eval",
        "category": "AI & ML",
        "aliases": ["llm", "rag", "langchain", "llamaindex", "embeddings", "vector db", "prompt engineering", "agents"],
        "keywords": ["rag", "chunking", "vector search", "reranking", "hallucination", "evaluation", "prompt", "structured output", "embeddings", "retrieval"],
        "concept_description": "Architecting retrieval-augmented generation pipelines, hybrid search, chunking strategies, structured JSON outputs, and automated LLM evaluation.",
        "base_hours_per_10_gap": 9.0,
        "resources": [
            {"title": "Anthropic — Building Effective Agents & Eval Workflows", "type": "Guide", "url": "https://www.anthropic.com/research/building-effective-agents"},
            {"title": "Pinecone / Sentence-Transformers RAG Patterns", "type": "Docs", "url": "https://www.sbert.net/"},
        ],
        "milestone_project": "Build a hybrid BM25 + dense-vector RAG assistant with citation verification and a 30-question faithfulness eval harness.",
    },
    "mlops_deployment": {
        "name": "MLOps & Model Serving",
        "category": "AI & ML",
        "aliases": ["mlops", "mlflow", "bentoml", "triton", "model serving", "drift", "onnx"],
        "keywords": ["mlflow", "model registry", "feature store", "data drift", "latency", "batching", "quantization", "onnx", "canary", "inference"],
        "concept_description": "Versioning models and datasets, serving low-latency inference APIs, monitoring data/concept drift, and automating retraining pipelines.",
        "base_hours_per_10_gap": 9.5,
        "resources": [
            {"title": "Made With ML — MLOps Production Architecture", "type": "Guide", "url": "https://madewithml.com/"},
            {"title": "Chip Huyen — Designing Machine Learning Systems Notes", "type": "Guide", "url": "https://huyenchip.com/"},
        ],
        "milestone_project": "Package an ONNX/FastAPI inference service with MLflow experiment tracking, latency histograms, and drift alerts.",
    },
    "api_backend": {
        "name": "REST APIs & Backend Architecture",
        "category": "Backend & Cloud",
        "aliases": ["fastapi", "express", "node.js", "nodejs", "django", "flask", "rest api", "graphql", "backend"],
        "keywords": ["rest", "fastapi", "express", "pydantic", "rate limiting", "pagination", "idempotency", "middleware", "webhooks", "validation"],
        "concept_description": "Designing resilient REST/HTTP services with schema validation, pagination, idempotency keys, error contracts, and async background jobs.",
        "base_hours_per_10_gap": 7.5,
        "resources": [
            {"title": "FastAPI Official Documentation — Dependencies & Async", "type": "Docs", "url": "https://fastapi.tiangolo.com/"},
            {"title": "Stripe API Design Patterns — Idempotency & Pagination", "type": "Guide", "url": "https://stripe.com/docs/api"},
        ],
        "milestone_project": "Build a rate-limited, paginated FastAPI microservice with OpenAPI contracts, background queues, and integration tests.",
    },
    "auth_security": {
        "name": "Auth & Application Security",
        "category": "Backend & Cloud",
        "aliases": ["jwt", "oauth", "oauth2", "rbac", "security", "owasp", "authentication"],
        "keywords": ["jwt", "oauth2", "pkce", "rbac", "cors", "csrf", "xss", "sql injection", "hashing", "bcrypt", "argon2"],
        "concept_description": "Implementing OAuth2/OIDC and JWT flows safely, RBAC authorization, password hashing, CORS policies, and OWASP Top 10 mitigations.",
        "base_hours_per_10_gap": 7.0,
        "resources": [
            {"title": "OWASP Cheat Sheet Series — Auth & API Security", "type": "Docs", "url": "https://cheatsheetseries.owasp.org/"},
            {"title": "OAuth 2.0 Simplified — PKCE & Token Lifecycles", "type": "Guide", "url": "https://www.oauth.com/"},
        ],
        "milestone_project": "Add short-lived JWT access tokens, rotating refresh tokens, Argon2 hashing, and role-based route guards.",
    },
    "docker_containers": {
        "name": "Docker & Containerization",
        "category": "Backend & Cloud",
        "aliases": ["docker", "dockerfile", "docker-compose", "containers", "containerization"],
        "keywords": ["docker", "multi-stage", "dockerfile", "compose", "alpine", "layer caching", "volumes", "healthcheck", "non-root", "image size"],
        "concept_description": "Writing slim multi-stage Dockerfiles, optimizing layer caching, orchestrating local stacks with Compose, and container security basics.",
        "base_hours_per_10_gap": 6.0,
        "resources": [
            {"title": "Docker Docs — Multi-Stage Builds & Best Practices", "type": "Docs", "url": "https://docs.docker.com/build/building/best-practices/"},
            {"title": "Docker Compose Networking & Healthchecks", "type": "Docs", "url": "https://docs.docker.com/compose/"},
        ],
        "milestone_project": "Containerize a multi-service FastAPI + Postgres + Redis stack using a non-root multi-stage build under 180 MB.",
    },
    "cloud_kubernetes": {
        "name": "Cloud Infra, K8s & Terraform",
        "category": "Backend & Cloud",
        "aliases": ["kubernetes", "k8s", "terraform", "aws", "gcp", "azure", "cloud", "iac"],
        "keywords": ["kubernetes", "pods", "hpa", "terraform", "iam", "vpc", "load balancer", "s3", "eks", "gke", "autoscaling"],
        "concept_description": "Provisioning cloud infrastructure with Terraform IaC, IAM least-privilege policies, Kubernetes deployments/probes/HPA, and managed cloud services.",
        "base_hours_per_10_gap": 10.5,
        "resources": [
            {"title": "Kubernetes Official Concepts — Workloads & Probes", "type": "Docs", "url": "https://kubernetes.io/docs/concepts/"},
            {"title": "HashiCorp Terraform Tutorials — State & Modules", "type": "Docs", "url": "https://developer.hashicorp.com/terraform/tutorials"},
        ],
        "milestone_project": "Provision an autoscaling Kubernetes service with liveness/readiness probes and Terraform-managed VPC + database.",
    },
    "system_design_caching": {
        "name": "Distributed Systems & Caching",
        "category": "Backend & Cloud",
        "aliases": ["redis", "kafka", "rabbitmq", "microservices", "system design", "caching", "distributed systems"],
        "keywords": ["redis", "cache-aside", "ttl", "kafka", "message queue", "sharding", "cap theorem", "circuit breaker", "backpressure", "latency"],
        "concept_description": "Designing scalable backend architectures with Redis caching patterns, async message queues, backpressure, circuit breakers, and partitioning.",
        "base_hours_per_10_gap": 10.0,
        "resources": [
            {"title": "System Design Primer — Caching, Queues & Sharding", "type": "Guide", "url": "https://github.com/donnemartin/system-design-primer"},
            {"title": "Redis Patterns — Cache-Aside & Stampede Prevention", "type": "Docs", "url": "https://redis.io/docs/"},
        ],
        "milestone_project": "Implement a cache-aside Redis layer with jittered TTLs, dead-letter queue retry handling, and p95 load testing.",
    },
    "observability_cicd": {
        "name": "Observability & CI/CD",
        "category": "Engineering Practices",
        "aliases": ["github actions", "ci/cd", "prometheus", "grafana", "opentelemetry", "monitoring", "logging"],
        "keywords": ["ci/cd", "github actions", "prometheus", "grafana", "opentelemetry", "tracing", "structured logging", "slo", "alerting", "canary"],
        "concept_description": "Automating lint/test/build pipelines in CI/CD, instrumenting OpenTelemetry traces and Prometheus metrics, and defining SLO-based alerts.",
        "base_hours_per_10_gap": 6.5,
        "resources": [
            {"title": "OpenTelemetry Docs — Traces, Metrics & Logs", "type": "Docs", "url": "https://opentelemetry.io/docs/"},
            {"title": "GitHub Actions Workflow Security & Caching", "type": "Docs", "url": "https://docs.github.com/en/actions"},
        ],
        "milestone_project": "Wire GitHub Actions CI with automated pytest/build checks plus Prometheus /metrics and OpenTelemetry request tracing.",
    },
    "react_typescript": {
        "name": "React & TypeScript",
        "category": "Frontend & Product",
        "aliases": ["react", "typescript", "ts", "tsx", "nextjs", "next.js", "hooks", "vite"],
        "keywords": ["react", "typescript", "hooks", "useeffect", "state management", "memoization", "generics", "vite", "ssr", "components"],
        "concept_description": "Building type-safe React applications with custom hooks, clean state boundaries, TypeScript discriminated unions, and performance optimization.",
        "base_hours_per_10_gap": 8.0,
        "resources": [
            {"title": "React Official Docs — Thinking in React & Effects", "type": "Docs", "url": "https://react.dev/learn"},
            {"title": "TypeScript Handbook — Narrowing & Generics", "type": "Docs", "url": "https://www.typescriptlang.org/docs/"},
        ],
        "milestone_project": "Build a typed React + Vite dashboard with optimistic updates, custom data-fetching hooks, and error boundaries.",
    },
    "frontend_ui_accessibility": {
        "name": "Modern CSS, Tailwind & A11y",
        "category": "Frontend & Product",
        "aliases": ["tailwind", "css", "html", "accessibility", "a11y", "responsive", "ui"],
        "keywords": ["tailwind", "flexbox", "grid", "wcag", "aria", "keyboard navigation", "responsive", "contrast", "semantic html", "design tokens"],
        "concept_description": "Crafting responsive layouts with Tailwind/CSS Grid, semantic HTML, WCAG keyboard & screen-reader accessibility, and cohesive design systems.",
        "base_hours_per_10_gap": 5.5,
        "resources": [
            {"title": "Web.dev Learn Accessibility & Layout", "type": "Docs", "url": "https://web.dev/learn/accessibility"},
            {"title": "Tailwind CSS Responsive & Token Patterns", "type": "Docs", "url": "https://tailwindcss.com/docs"},
        ],
        "milestone_project": "Audit and refactor an interactive form & data table to full WCAG AA keyboard and screen-reader compliance.",
    },
    "data_visualization": {
        "name": "BI Dashboards & Data Storytelling",
        "category": "Frontend & Product",
        "aliases": ["tableau", "power bi", "looker", "matplotlib", "recharts", "plotly", "bi", "dashboards"],
        "keywords": ["tableau", "power bi", "kpi", "cohort", "funnel", "dashboard", "visualization", "storytelling", "dax", "recharts"],
        "concept_description": "Translating raw metrics into executive KPI dashboards, cohort/funnel visuals, clear chart encodings, and decision-oriented narratives.",
        "base_hours_per_10_gap": 6.0,
        "resources": [
            {"title": "Storytelling with Data — Chart Selection & Clutter Removal", "type": "Guide", "url": "https://www.storytellingwithdata.com/"},
            {"title": "Recharts / Apache ECharts Visualization Cookbook", "type": "Docs", "url": "https://recharts.org/en-US/"},
        ],
        "milestone_project": "Create an interactive retention cohort and funnel dashboard with annotated anomaly callouts for product leadership.",
    },
    "testing_git_workflow": {
        "name": "Testing, Git & Code Quality",
        "category": "Engineering Practices",
        "aliases": ["git", "unit testing", "integration testing", "tdd", "playwright", "vitest", "jest"],
        "keywords": ["git", "rebase", "pull request", "mocking", "integration test", "coverage", "e2e", "linting", "refactoring", "regression"],
        "concept_description": "Practicing disciplined Git workflows, writing isolated unit and integration tests with mocks/fixtures, and maintaining high code quality.",
        "base_hours_per_10_gap": 5.0,
        "resources": [
            {"title": "Testing Trophy — Integration vs Unit Balance", "type": "Guide", "url": "https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications"},
            {"title": "Atlassian Git Tutorials — Rebasing & Branching", "type": "Guide", "url": "https://www.atlassian.com/git/tutorials"},
        ],
        "milestone_project": "Achieve 85%+ meaningful branch coverage across core business logic with deterministic API integration tests.",
    },
    "embedded_c_firmware": {
        "name": "Embedded C, RTOS & Firmware",
        "category": "Hardware & Embedded",
        "aliases": ["embedded c", "firmware", "microcontroller", "stm32", "arduino", "esp32", "rtos", "freertos", "uart", "i2c", "spi"],
        "keywords": ["embedded c", "firmware", "microcontroller", "rtos", "interrupt", "dma", "uart", "i2c", "spi", "memory-mapped", "bare metal", "peripheral"],
        "concept_description": "Writing deterministic embedded C for microcontrollers, handling interrupts, DMA and peripheral buses, and structuring RTOS tasks with bounded latency.",
        "base_hours_per_10_gap": 8.0,
        "resources": [
            {"title": "FreeRTOS — Tasks, Queues & Scheduling Guide", "type": "Docs", "url": "https://www.freertos.org/Documentation/RTOS_book.html"},
            {"title": "STM32 HAL & Peripheral Driver Documentation", "type": "Docs", "url": "https://www.st.com/en/embedded-software/stm32cube-mcu-mpu-packages.html"},
        ],
        "milestone_project": "Build a bare-metal STM32 sensor node with interrupt-driven sampling, UART telemetry, and a bounded-latency RTOS task pipeline.",
    },
    "vlsi_hardware_design": {
        "name": "VLSI, RTL & Hardware Design",
        "category": "Hardware & Embedded",
        "aliases": ["vlsi", "rtl", "verilog", "systemverilog", "fpga", "asic", "tapeout", "cadence", "synopsys", "timing closure"],
        "keywords": ["vlsi", "verilog", "systemverilog", "fpga", "asic", "synthesis", "timing closure", "clock domain", "testbench", "uvm", "power analysis"],
        "concept_description": "Designing synthesizable RTL, verifying with self-checking testbenches, closing timing across clock domains, and reasoning about power, area and performance.",
        "base_hours_per_10_gap": 10.0,
        "resources": [
            {"title": "ASIC-World — Verilog & SystemVerilog Tutorials", "type": "Guide", "url": "https://www.asic-world.com/"},
            {"title": "VLSI Universe — Timing & Synthesis Fundamentals", "type": "Guide", "url": "https://vlsiuniverse.blogspot.com/"},
        ],
        "milestone_project": "Implement and verify a parameterized AXI-stream FIFO in SystemVerilog with assertions, coverage, and a timing-closed synthesis report.",
    },
    "iot_robotics": {
        "name": "IoT, Sensors & Robotics",
        "category": "Hardware & Embedded",
        "aliases": ["iot", "ros", "ros2", "mqtt", "sensor fusion", "robotics", "raspberry pi", "edge device", "telemetry", "actuator"],
        "keywords": ["iot", "mqtt", "ros2", "sensor fusion", "kalman filter", "telemetry", "edge device", "actuator", "lidar", "real-time control", "ota"],
        "concept_description": "Building connected sensor/actuator systems, fusing noisy telemetry, streaming over MQTT, and coordinating real-time robot or edge-device control loops.",
        "base_hours_per_10_gap": 8.5,
        "resources": [
            {"title": "ROS 2 Tutorials — Nodes, Topics & Launch Files", "type": "Docs", "url": "https://docs.ros.org/en/rolling/Tutorials.html"},
            {"title": "MQTT Essentials — Pub/Sub & QoS Patterns", "type": "Guide", "url": "https://mqtt.org/"},
        ],
        "milestone_project": "Ship an MQTT-connected robot telemetry pipeline with sensor fusion, remote commands, and over-the-air firmware updates.",
    },
    "cad_bim_modeling": {
        "name": "CAD, BIM & 3D Modeling",
        "category": "Core Engineering",
        "aliases": ["autocad", "solidworks", "revit", "bim", "catia", "creo", "navisworks", "3d modeling", "cad", "primavera"],
        "keywords": ["autocad", "revit", "bim", "solidworks", "clash detection", "parametric model", "navisworks", "shop drawings", "quantity takeoff", "iso 19650"],
        "concept_description": "Authoring coordinated CAD/BIM models, running clash detection, maintaining parametric families, and extracting quantities and construction-ready drawings.",
        "base_hours_per_10_gap": 7.5,
        "resources": [
            {"title": "Autodesk Revit — BIM Coordination Workflows", "type": "Docs", "url": "https://www.autodesk.com/solutions/bim"},
            {"title": "Dassault SOLIDWORKS — Parametric Design Essentials", "type": "Guide", "url": "https://www.solidworks.com/"},
        ],
        "milestone_project": "Coordinate a federated BIM model across architecture and MEP, resolve clashes, and export a quantity takeoff with a construction schedule.",
    },
    "engineering_simulation": {
        "name": "MATLAB, Simulink & FEA Simulation",
        "category": "Core Engineering",
        "aliases": ["matlab", "simulink", "ansys", "fea", "finite element", "cfd", "systems thinking", "numerical simulation", "structural analysis"],
        "keywords": ["matlab", "simulink", "ansys", "fea", "finite element", "cfd", "boundary conditions", "mesh convergence", "systems thinking", "sensitivity analysis", "digital twin"],
        "concept_description": "Modeling physical systems in MATLAB/Simulink, running mesh-converged FEA/CFD studies, and validating simulation assumptions against measured behavior.",
        "base_hours_per_10_gap": 9.0,
        "resources": [
            {"title": "MATLAB & Simulink — Modeling Dynamic Systems", "type": "Docs", "url": "https://www.mathworks.com/help/simulink/"},
            {"title": "Ansys — FEA Boundary Conditions & Mesh Convergence", "type": "Guide", "url": "https://www.ansys.com/"},
        ],
        "milestone_project": "Build a validated Simulink digital twin and an FEA study with mesh convergence, sensitivity analysis, and measured-data comparison.",
    },
    "industrial_automation": {
        "name": "PLC, SCADA & Industrial Automation",
        "category": "Core Engineering",
        "aliases": ["plc", "scada", "ladder logic", "hmi", "industrial automation", "opc ua", "modbus", "control systems"],
        "keywords": ["plc", "scada", "ladder logic", "hmi", "opc ua", "modbus", "pid control", "interlock", "safety instrumented", "commissioning", "historian"],
        "concept_description": "Programming PLC control logic, wiring SCADA/HMI telemetry, tuning PID loops, and commissioning fail-safe interlocks in industrial systems.",
        "base_hours_per_10_gap": 8.0,
        "resources": [
            {"title": "Siemens TIA Portal — PLC & HMI Fundamentals", "type": "Docs", "url": "https://www.siemens.com/global/en/products/automation/industry-software/automation-software/tia-portal.html"},
            {"title": "OPC Foundation — OPC UA & Industrial Interoperability", "type": "Docs", "url": "https://opcfoundation.org/"},
        ],
        "milestone_project": "Automate a conveyor line with PLC interlocks, PID speed control, and a SCADA historian dashboard with alarm escalation.",
    },
    "qa_test_automation": {
        "name": "QA & Test Automation",
        "category": "Engineering Practices",
        "aliases": ["selenium", "cypress", "playwright", "test automation", "qa engineer", "manual testing", "appium", "postman", "regression suite"],
        "keywords": ["selenium", "cypress", "playwright", "test automation", "page object", "flaky test", "regression suite", "api testing", "postman", "test plan", "appium"],
        "concept_description": "Designing risk-based test plans, building stable UI/API automation suites, and diagnosing flaky tests with deterministic fixtures and CI reporting.",
        "base_hours_per_10_gap": 5.5,
        "resources": [
            {"title": "Playwright — End-to-End Testing Best Practices", "type": "Docs", "url": "https://playwright.dev/docs/best-practices"},
            {"title": "Ministry of Testing — Risk-Based Test Strategy", "type": "Guide", "url": "https://www.ministryoftesting.com/"},
        ],
        "milestone_project": "Build a CI-gated Playwright + API automation suite with page objects, fixture isolation, flake quarantine, and coverage reporting.",
    },
    "business_analytics": {
        "name": "Business, Finance & Ops Analytics",
        "category": "Business & Product",
        "aliases": ["financial modeling", "forecasting", "excel", "operations analytics", "revenue operations", "fp&a", "business analysis", "kpi reporting"],
        "keywords": ["financial model", "forecast", "variance analysis", "unit economics", "revenue operations", "kpi", "excel", "scenario analysis", "pipeline analytics", "stakeholder"],
        "concept_description": "Translating operational and financial data into forecasts, variance analysis, unit economics, and decision-ready KPI narratives for stakeholders.",
        "base_hours_per_10_gap": 5.5,
        "resources": [
            {"title": "CFI — Financial Modeling & Forecasting Fundamentals", "type": "Course", "url": "https://corporatefinanceinstitute.com/"},
            {"title": "Google — Data-Driven Decision Making", "type": "Course", "url": "https://grow.google/certificates/"},
        ],
        "milestone_project": "Build a driver-based revenue forecast with scenario analysis, variance bridges, and an executive KPI narrative.",
    },
    "data_engineering_pipelines": {
        "name": "Data Pipelines & Data Engineering",
        "category": "Programming & Data",
        "aliases": ["airflow", "dbt", "spark", "pyspark", "snowflake", "databricks", "etl pipeline", "data pipeline", "data warehouse"],
        "keywords": ["airflow", "dbt", "spark", "etl", "elt", "data warehouse", "orchestration", "idempotent", "partitioning", "data quality", "lineage", "snowflake"],
        "concept_description": "Building idempotent batch/stream data pipelines with orchestration, partitioning, lineage, and data-quality contracts across a warehouse or lakehouse.",
        "base_hours_per_10_gap": 8.0,
        "resources": [
            {"title": "Apache Airflow — DAG Authoring & Scheduling", "type": "Docs", "url": "https://airflow.apache.org/docs/"},
            {"title": "dbt Learn — Modeling, Tests & Lineage", "type": "Course", "url": "https://learn.getdbt.com/"},
        ],
        "milestone_project": "Ship an orchestrated ELT pipeline with incremental models, freshness tests, lineage docs, and idempotent backfills.",
    },
}


ROLE_MATRIX: Dict[RoleId, RoleDefinition] = {
    "ai_ml_engineer": RoleDefinition(
        role_id="ai_ml_engineer",
        title="AI / ML Engineer",
        short_title="AI / ML Engineer",
        domain_track="Data & AI",
        tagline="Production ML pipelines, PyTorch modeling, LLM/RAG evaluation & MLOps serving",
        description="Designs, trains, evaluates, and deploys machine learning and LLM-powered systems into reliable production services.",
        core_focus=["PyTorch & Deep Learning", "LLM/RAG Evaluation", "Scikit-Learn & Feature Pipelines", "MLOps & Model Serving"],
        requirements=[
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.90, target_score=85, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="machine_learning", skill_name="Classical ML & Scikit-Learn", category="AI & ML", weight=0.95, target_score=82, hours_per_10_gap=9.0),
            RoleSkillRequirement(skill_id="deep_learning", skill_name="Deep Learning & PyTorch", category="AI & ML", weight=0.90, target_score=78, hours_per_10_gap=11.0),
            RoleSkillRequirement(skill_id="llm_rag_systems", skill_name="LLM Systems, RAG & Eval", category="AI & ML", weight=0.92, target_score=80, hours_per_10_gap=9.0),
            RoleSkillRequirement(skill_id="mlops_deployment", skill_name="MLOps & Model Serving", category="AI & ML", weight=0.82, target_score=75, hours_per_10_gap=9.5),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.75, target_score=80, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="statistics_experimentation", skill_name="Statistics & A/B Testing", category="AI & ML", weight=0.72, target_score=75, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.68, target_score=72, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.65, target_score=70, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.60, target_score=72, hours_per_10_gap=7.0),
        ],
    ),
    "fullstack_dev": RoleDefinition(
        role_id="fullstack_dev",
        title="Full-Stack Web Developer",
        short_title="Full-Stack Dev",
        domain_track="Software Engineering",
        tagline="End-to-end TypeScript/React interfaces backed by secure APIs, SQL & CI/CD",
        description="Owns user-facing React experiences, backend API contracts, relational databases, authentication, and automated deployment.",
        core_focus=["React & TypeScript", "REST APIs & Backend", "SQL Schema Design", "Auth & Testing"],
        requirements=[
            RoleSkillRequirement(skill_id="react_typescript", skill_name="React & TypeScript", category="Frontend & Product", weight=0.95, target_score=85, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.92, target_score=82, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.84, target_score=78, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="frontend_ui_accessibility", skill_name="Modern CSS, Tailwind & A11y", category="Frontend & Product", weight=0.78, target_score=80, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="auth_security", skill_name="Auth & Application Security", category="Backend & Cloud", weight=0.80, target_score=75, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.76, target_score=78, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.68, target_score=70, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.64, target_score=70, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.58, target_score=65, hours_per_10_gap=10.0),
        ],
    ),
    "data_analyst": RoleDefinition(
        role_id="data_analyst",
        title="Data Analyst / Analytics Engineer",
        short_title="Data Analyst",
        domain_track="Data & AI",
        tagline="Decision-grade SQL, statistical A/B experimentation & executive BI storytelling",
        description="Turns messy product and revenue telemetry into trustworthy metrics, rigorous experiments, and clear stakeholder dashboards.",
        core_focus=["SQL Window Functions", "Statistics & A/B Testing", "Data Wrangling", "BI & Data Storytelling"],
        requirements=[
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.98, target_score=88, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="statistics_experimentation", skill_name="Statistics & A/B Testing", category="AI & ML", weight=0.92, target_score=82, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="data_visualization", skill_name="BI Dashboards & Data Storytelling", category="Frontend & Product", weight=0.90, target_score=85, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.86, target_score=82, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.72, target_score=72, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="machine_learning", skill_name="Classical ML & Scikit-Learn", category="AI & ML", weight=0.55, target_score=62, hours_per_10_gap=9.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.50, target_score=65, hours_per_10_gap=5.0),
        ],
    ),
    "cloud_backend_engineer": RoleDefinition(
        role_id="cloud_backend_engineer",
        title="Cloud & DevOps Engineer",
        short_title="Cloud / DevOps",
        domain_track="Cloud & DevOps",
        tagline="High-throughput APIs, distributed caching, Kubernetes/IaC & production observability",
        description="Architects fault-tolerant backend platforms, cloud infrastructure, container orchestration, and SLO-backed observability.",
        core_focus=["Distributed Systems & Caching", "Cloud Infra & K8s", "API Architecture", "Observability & Security"],
        requirements=[
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.95, target_score=85, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.92, target_score=82, hours_per_10_gap=10.0),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.86, target_score=82, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.88, target_score=82, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="cloud_kubernetes", skill_name="Cloud Infra, K8s & Terraform", category="Backend & Cloud", weight=0.90, target_score=80, hours_per_10_gap=10.5),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.84, target_score=78, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="auth_security", skill_name="Auth & Application Security", category="Backend & Cloud", weight=0.80, target_score=78, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.78, target_score=78, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.74, target_score=76, hours_per_10_gap=5.0),
        ],
    ),
    "backend_distributed": RoleDefinition(
        role_id="backend_distributed",
        title="Backend & Distributed Systems Engineer",
        short_title="Backend Systems",
        domain_track="Software Engineering",
        tagline="Resilient service contracts, distributed caching, queues, auth & SLO-backed operations",
        description="Designs and operates distributed backend platforms where correctness, idempotency, latency and failure isolation are first-class requirements.",
        core_focus=["API Architecture", "Distributed Systems & Caching", "Kubernetes & CI/CD", "Auth & Observability"],
        requirements=[
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.95, target_score=85, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.94, target_score=84, hours_per_10_gap=10.0),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.86, target_score=82, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.84, target_score=80, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.82, target_score=80, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="cloud_kubernetes", skill_name="Cloud Infra, K8s & Terraform", category="Backend & Cloud", weight=0.78, target_score=76, hours_per_10_gap=10.5),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.78, target_score=76, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="auth_security", skill_name="Auth & Application Security", category="Backend & Cloud", weight=0.76, target_score=75, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.72, target_score=75, hours_per_10_gap=5.0),
        ],
    ),
    "python_backend_dev": RoleDefinition(
        role_id="python_backend_dev",
        title="Python Backend Developer",
        short_title="Python Backend",
        domain_track="Civil & Core Engineering → Tech",
        tagline="Python services, SQL schemas, ETL pipelines & API testing for engineering-domain data",
        description="Builds Python-backed services and data pipelines, often translating physical/engineering domain models into reliable software.",
        core_focus=["Python Services", "SQL & Data Modeling", "ETL & Data Quality", "API Testing"],
        requirements=[
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.94, target_score=86, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.88, target_score=82, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.84, target_score=80, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.74, target_score=76, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.72, target_score=76, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="data_engineering_pipelines", skill_name="Data Pipelines & Data Engineering", category="Programming & Data", weight=0.70, target_score=72, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.66, target_score=72, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="auth_security", skill_name="Auth & Application Security", category="Backend & Cloud", weight=0.62, target_score=70, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="engineering_simulation", skill_name="MATLAB, Simulink & FEA Simulation", category="Core Engineering", weight=0.52, target_score=62, hours_per_10_gap=9.0),
        ],
    ),
    "bim_construction_tech": RoleDefinition(
        role_id="bim_construction_tech",
        title="BIM / Construction Tech Software Developer",
        short_title="BIM / ConTech",
        domain_track="Civil & Core Engineering → Tech",
        tagline="BIM data platforms, construction dashboards & Python/SQL tooling for built-environment teams",
        description="Bridges civil/structural domain expertise with software delivery: BIM data models, construction analytics, and internal engineering tools.",
        core_focus=["BIM & CAD Data Models", "Python Tooling", "SQL Reporting", "Construction Dashboards"],
        requirements=[
            RoleSkillRequirement(skill_id="cad_bim_modeling", skill_name="CAD, BIM & 3D Modeling", category="Core Engineering", weight=0.96, target_score=88, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.80, target_score=78, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.78, target_score=76, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="engineering_simulation", skill_name="MATLAB, Simulink & FEA Simulation", category="Core Engineering", weight=0.68, target_score=72, hours_per_10_gap=9.0),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.66, target_score=70, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="react_typescript", skill_name="React & TypeScript", category="Frontend & Product", weight=0.62, target_score=68, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="data_visualization", skill_name="BI Dashboards & Data Storytelling", category="Frontend & Product", weight=0.60, target_score=70, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.58, target_score=70, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="frontend_ui_accessibility", skill_name="Modern CSS, Tailwind & A11y", category="Frontend & Product", weight=0.55, target_score=68, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.46, target_score=62, hours_per_10_gap=6.0),
        ],
    ),
    "simulation_devops": RoleDefinition(
        role_id="simulation_devops",
        title="Simulation / DevOps & Automation Engineer",
        short_title="Sim / DevOps",
        domain_track="Civil & Core Engineering → Tech",
        tagline="Engineering simulation automation, CI/CD for CAE models & infrastructure-as-code",
        description="Automates simulation and engineering workflows with Python, containers, CI/CD and cloud orchestration so physical models ship as reliable software services.",
        core_focus=["Simulation Automation", "Industrial Controls", "Containers & CI/CD", "Cloud Infrastructure"],
        requirements=[
            RoleSkillRequirement(skill_id="engineering_simulation", skill_name="MATLAB, Simulink & FEA Simulation", category="Core Engineering", weight=0.94, target_score=86, hours_per_10_gap=9.0),
            RoleSkillRequirement(skill_id="industrial_automation", skill_name="PLC, SCADA & Industrial Automation", category="Core Engineering", weight=0.86, target_score=80, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.86, target_score=80, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.80, target_score=76, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.80, target_score=78, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="cloud_kubernetes", skill_name="Cloud Infra, K8s & Terraform", category="Backend & Cloud", weight=0.78, target_score=76, hours_per_10_gap=10.5),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.72, target_score=74, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.70, target_score=74, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.68, target_score=72, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.58, target_score=66, hours_per_10_gap=10.0),
        ],
    ),
    "product_data_engineer": RoleDefinition(
        role_id="product_data_engineer",
        title="Product / Data Engineer",
        short_title="Product Data Eng",
        domain_track="Business & Non-Tech → Tech",
        tagline="Product analytics pipelines, warehouse modeling & business-metric data contracts",
        description="Turns business and operations metrics into trustworthy product data models, orchestrated pipelines, and analytics-ready warehouses.",
        core_focus=["Data Pipelines", "Warehouse Modeling", "Business Metric Design", "Analytics APIs"],
        requirements=[
            RoleSkillRequirement(skill_id="data_engineering_pipelines", skill_name="Data Pipelines & Data Engineering", category="Programming & Data", weight=0.95, target_score=84, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.90, target_score=84, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.86, target_score=80, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.85, target_score=82, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="business_analytics", skill_name="Business, Finance & Ops Analytics", category="Business & Product", weight=0.80, target_score=76, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.74, target_score=74, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="data_visualization", skill_name="BI Dashboards & Data Storytelling", category="Frontend & Product", weight=0.70, target_score=74, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.66, target_score=72, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.64, target_score=70, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="machine_learning", skill_name="Classical ML & Scikit-Learn", category="AI & ML", weight=0.50, target_score=62, hours_per_10_gap=9.0),
        ],
    ),
    "sdet_automation": RoleDefinition(
        role_id="sdet_automation",
        title="SDET / Automation Engineer",
        short_title="SDET / Automation",
        domain_track="Business & Non-Tech → Tech",
        tagline="Risk-based test strategy, Playwright/API automation, CI gating & quality observability",
        description="Owns quality engineering end to end: test strategy, deterministic UI/API automation, CI enforcement, and production quality signals.",
        core_focus=["Test Automation", "API Testing", "CI Quality Gates", "Quality Observability"],
        requirements=[
            RoleSkillRequirement(skill_id="qa_test_automation", skill_name="QA & Test Automation", category="Engineering Practices", weight=0.98, target_score=88, hours_per_10_gap=5.5),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.94, target_score=84, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.82, target_score=78, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.78, target_score=76, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.76, target_score=76, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.64, target_score=70, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="react_typescript", skill_name="React & TypeScript", category="Frontend & Product", weight=0.60, target_score=68, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="sql_databases", skill_name="SQL & Relational Modeling", category="Programming & Data", weight=0.60, target_score=68, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="auth_security", skill_name="Auth & Application Security", category="Backend & Cloud", weight=0.55, target_score=66, hours_per_10_gap=7.0),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.50, target_score=62, hours_per_10_gap=10.0),
        ],
    ),
    "edge_software_dev": RoleDefinition(
        role_id="edge_software_dev",
        title="Cloud / Edge Software Developer",
        short_title="Cloud / Edge Dev",
        domain_track="Hardware → Software",
        tagline="IoT/edge services, firmware-to-cloud APIs, containerized deployment & device telemetry",
        description="Builds software for connected devices and edge fleets: device APIs, telemetry pipelines, containerized deployment, and cloud-edge orchestration.",
        core_focus=["Embedded & IoT Systems", "Edge APIs", "Containers & Orchestration", "Device Telemetry"],
        requirements=[
            RoleSkillRequirement(skill_id="embedded_c_firmware", skill_name="Embedded C, RTOS & Firmware", category="Hardware & Embedded", weight=0.92, target_score=84, hours_per_10_gap=8.0),
            RoleSkillRequirement(skill_id="iot_robotics", skill_name="IoT, Sensors & Robotics", category="Hardware & Embedded", weight=0.90, target_score=82, hours_per_10_gap=8.5),
            RoleSkillRequirement(skill_id="python", skill_name="Python Engineering", category="Programming & Data", weight=0.84, target_score=78, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="api_backend", skill_name="REST APIs & Backend Architecture", category="Backend & Cloud", weight=0.78, target_score=76, hours_per_10_gap=7.5),
            RoleSkillRequirement(skill_id="docker_containers", skill_name="Docker & Containerization", category="Backend & Cloud", weight=0.70, target_score=72, hours_per_10_gap=6.0),
            RoleSkillRequirement(skill_id="cloud_kubernetes", skill_name="Cloud Infra, K8s & Terraform", category="Backend & Cloud", weight=0.68, target_score=72, hours_per_10_gap=10.5),
            RoleSkillRequirement(skill_id="testing_git_workflow", skill_name="Testing, Git & Code Quality", category="Engineering Practices", weight=0.66, target_score=72, hours_per_10_gap=5.0),
            RoleSkillRequirement(skill_id="system_design_caching", skill_name="Distributed Systems & Caching", category="Backend & Cloud", weight=0.62, target_score=68, hours_per_10_gap=10.0),
            RoleSkillRequirement(skill_id="observability_cicd", skill_name="Observability & CI/CD", category="Engineering Practices", weight=0.62, target_score=70, hours_per_10_gap=6.5),
            RoleSkillRequirement(skill_id="data_wrangling", skill_name="Data Wrangling & EDA", category="Programming & Data", weight=0.60, target_score=70, hours_per_10_gap=5.5),
        ],
    ),
}


DEMO_PERSONAS: List[PersonaPreset] = [
    PersonaPreset(
        id="maya_ml_pivot",
        name="Maya Lin",
        headline="Senior Data Analyst -> AI / ML Engineer",
        experience_level="3.5 yrs industry experience",
        current_role="Product Data Analyst",
        recommended_target_role="ai_ml_engineer",
        bio="Strong SQL, Pandas, Python scripting, and A/B testing background; pivoting into production ML and LLM/RAG systems.",
        highlights=["Strong SQL & Pandas", "A/B Experimentation", "Needs PyTorch, RAG Eval & MLOps"],
        raw_text=(
            "Maya Lin — Product Data Analyst (3.5 years)\n"
            "Summary: Quantitative analyst with 3+ years building automated Python ETL scripts, PostgreSQL analytics warehouses, "
            "and executive KPI dashboards in Tableau. Experienced in hypothesis testing, power analysis, and A/B experiments.\n"
            "Technical Experience:\n"
            "- Wrote modular Python data pipelines using pandas, numpy, and pytest to clean 12M+ daily product telemetry rows.\n"
            "- Optimized complex PostgreSQL queries with CTEs, window functions, and composite indexing, cutting dashboard latency by 55%.\n"
            "- Built an initial scikit-learn churn baseline (logistic regression and random forest with cross-validation) for customer success.\n"
            "- Experimented in a hackathon with a basic RAG prototype using embeddings and FastAPI, and ran simple Docker containers locally.\n"
            "- Learning PyTorch neural network fine-tuning and MLOps model serving patterns."
        ),
    ),
    PersonaPreset(
        id="devon_frontend_fs",
        name="Devon Brooks",
        headline="Frontend UI Engineer -> Full-Stack Developer",
        experience_level="2.5 yrs industry experience",
        current_role="React Frontend Developer",
        recommended_target_role="fullstack_dev",
        bio="Crafts accessible, fast React + TypeScript interfaces; expanding into backend APIs, relational schemas, auth, and Docker.",
        highlights=["Expert React & TypeScript", "Tailwind & WCAG A11y", "Needs REST APIs, SQL & Auth Security"],
        raw_text=(
            "Devon Brooks — React Frontend Engineer (2.5 years)\n"
            "Summary: Product-focused UI engineer specializing in React, TypeScript, Vite, Tailwind CSS, and WCAG AA accessibility.\n"
            "Technical Experience:\n"
            "- Architected a design system and interactive analytics UI in React and TypeScript with custom hooks, Recharts, and responsive CSS Grid.\n"
            "- Maintained 90% component test coverage using Vitest and Playwright alongside GitHub Actions pull-request checks.\n"
            "- Consumed REST APIs and built small Node.js/Express mock endpoints for local prototyping.\n"
            "- Familiar with basic SQL SELECT queries and JWT token decoding on the client, currently studying PostgreSQL schema design, "
            "OAuth2/RBAC security, and Docker Compose for full-stack deployment."
        ),
    ),
    PersonaPreset(
        id="arjun_cloud_grad",
        name="Arjun Mehta",
        headline="CS New Grad -> Cloud & Backend Engineer",
        experience_level="Internships + Capstone",
        current_role="Software Engineering Intern",
        recommended_target_role="cloud_backend_engineer",
        bio="Strong Python, FastAPI, Git, and relational database fundamentals; needs distributed caching, Kubernetes/Terraform, and observability.",
        highlights=["Solid FastAPI & Python", "Docker & Unit Testing", "Needs K8s/Terraform, Redis & Tracing"],
        raw_text=(
            "Arjun Mehta — B.S. Computer Science & Backend SWE Intern\n"
            "Summary: Backend-leaning CS graduate with two software engineering internships building Python microservices and SQL schemas.\n"
            "Technical Experience:\n"
            "- Built FastAPI REST services with Pydantic validation, pagination, and pytest integration tests using Git feature branches and CI.\n"
            "- Designed PostgreSQL tables and migrations for an e-commerce capstone handling orders, joins, and transactions.\n"
            "- Containerized the backend API with multi-stage Dockerfiles and Docker Compose for local development.\n"
            "- Implemented basic JWT login middleware; exploring Redis cache-aside patterns, Kubernetes deployments, Terraform IaC, and OpenTelemetry tracing."
        ),
    ),
    PersonaPreset(
        id="sofia_ops_data",
        name="Sofia Patel",
        headline="Business Ops Lead -> Product Data Analyst",
        experience_level="4 yrs operations & BI",
        current_role="Revenue Operations Specialist",
        recommended_target_role="data_analyst",
        bio="Deep domain intuition and BI dashboarding; accelerating SQL depth, Python data wrangling, and rigorous A/B testing.",
        highlights=["Executive BI Storytelling", "KPI & Funnel Design", "Needs Advanced SQL, Python & Statistics"],
        raw_text=(
            "Sofia Patel — Revenue Operations & BI Specialist (4 years)\n"
            "Summary: Operations lead translating CRM and billing data into weekly executive KPI dashboards and conversion funnels.\n"
            "Technical Experience:\n"
            "- Built Tableau and Power BI executive dashboards tracking cohort retention, funnel drop-off, and ARR pacing.\n"
            "- Wrote intermediate SQL queries (SELECT, GROUP BY, basic JOINs) to pull weekly pipeline reports from PostgreSQL.\n"
            "- Ran basic spreadsheet conversion comparisons and confidence interval checks for marketing campaigns.\n"
            "- Learning Python and pandas for automated data cleaning and deeper statistical A/B experimentation."
        ),
    ),
    PersonaPreset(
        id="ravi_vlsi_ai",
        name="Ravi Deshmukh",
        headline="VLSI / Firmware Engineer -> AI / ML Systems Engineer",
        experience_level="4 yrs hardware experience",
        current_role="VLSI Firmware Engineer",
        recommended_target_role="ai_ml_engineer",
        bio="Strong SystemVerilog RTL, embedded C firmware, RTOS, and MATLAB signal analysis; pivoting into production ML and LLM/RAG systems.",
        highlights=["SystemVerilog RTL & FPGA", "Embedded C + FreeRTOS", "Needs PyTorch, RAG Eval & MLOps"],
        raw_text=(
            "Ravi Deshmukh — VLSI & Embedded Firmware Engineer (4 years)\n"
            "Summary: Hardware engineer with 4 years designing SystemVerilog RTL blocks, bringing up FPGA prototypes, "
            "and writing embedded C firmware on STM32 microcontrollers with FreeRTOS, UART, I2C, and SPI peripherals.\n"
            "Technical Experience:\n"
            "- Designed and verified synthesizable SystemVerilog RTL for a packet-processing block, closing timing and achieving 92% functional coverage with self-checking testbenches.\n"
            "- Wrote embedded C firmware with interrupt-driven DMA sampling and FreeRTOS tasks, cutting sensor latency by 38%.\n"
            "- Automated bench regression and lab instrumentation with modular Python scripts and pytest fixtures.\n"
            "- Modeled signal-processing pipelines in MATLAB and Simulink, validating filters against measured hardware traces.\n"
            "- Built a small scikit-learn anomaly detector on device telemetry; exploring PyTorch, RAG evaluation, MLOps model serving, and Docker."
        ),
    ),
    PersonaPreset(
        id="aisha_civil_bim",
        name="Aisha Khan",
        headline="Civil Site Engineer -> BIM / Construction Tech Developer",
        experience_level="5 yrs civil & site delivery",
        current_role="Civil Site Engineer",
        recommended_target_role="bim_construction_tech",
        bio="Deep AutoCAD/Revit BIM coordination, clash detection, and construction analytics; expanding Python, SQL, and software delivery skills.",
        highlights=["Revit BIM & Clash Detection", "Primavera + Quantity Takeoff", "Needs Python APIs, SQL & React"],
        raw_text=(
            "Aisha Khan — Civil Site Engineer & BIM Coordinator (5 years)\n"
            "Summary: Site engineer coordinating Revit BIM models, AutoCAD shop drawings, and Navisworks clash detection across commercial projects.\n"
            "Technical Experience:\n"
            "- Coordinated a federated Revit BIM model across architecture and MEP, resolving 240+ Navisworks clashes and maintaining ISO 19650 information standards.\n"
            "- Automated quantity takeoff and progress reporting with Python scripts and pandas, reducing weekly reporting effort by 12 hours.\n"
            "- Built SQL reporting views and Excel KPI dashboards for cost variance, forecast-to-complete, and revenue operations reviews.\n"
            "- Ran structural analysis and MATLAB calculations for load cases, and managed Primavera P6 construction schedules.\n"
            "- Learning REST API development and React dashboards to turn construction data into internal software tools."
        ),
    ),
    PersonaPreset(
        id="diego_mech_automation",
        name="Diego Ortega",
        headline="Mechanical Design Engineer -> Simulation / DevOps Automation Engineer",
        experience_level="4.5 yrs mechanical design",
        current_role="Mechanical Design Engineer",
        recommended_target_role="simulation_devops",
        bio="SolidWorks and ANSYS FEA depth plus MATLAB/Simulink modeling and PLC commissioning; moving into simulation automation and cloud CI/CD.",
        highlights=["ANSYS FEA & MATLAB/Simulink", "PLC/SCADA Commissioning", "Needs Docker, Terraform & CI/CD"],
        raw_text=(
            "Diego Ortega — Mechanical Design Engineer (4.5 years)\n"
            "Summary: Mechanical design engineer owning SolidWorks CAD, ANSYS FEA studies, MATLAB/Simulink system models, and PLC/SCADA commissioning for automated production cells.\n"
            "Technical Experience:\n"
            "- Ran ANSYS FEA studies with mesh convergence and sensitivity analysis, validating structural and thermal assumptions against test data.\n"
            "- Modeled and tuned PID control loops in MATLAB/Simulink for a conveyor automation system.\n"
            "- Commissioned PLC ladder logic and SCADA/HMI telemetry with Modbus and OPC UA interfaces, including fail-safe interlocks.\n"
            "- Automated simulation setup and report generation with Python scripts, Git version control, and pytest checks.\n"
            "- Containerized engineering tooling with Docker and built GitHub Actions CI pipelines; exploring Kubernetes, Terraform, and Prometheus observability."
        ),
    ),
]


DOMAIN_TRACK_ORDER: List[str] = [
    "Hardware → Software",
    "Civil & Core Engineering → Tech",
    "Business & Non-Tech → Tech",
    "Data & AI",
    "Software Engineering",
    "Cloud & DevOps",
]


# Cross-domain transferable skills surfaced even when they are not direct role requirements.
TRANSFERABLE_BRIDGES: Dict[str, List[Dict[str, str]]] = {
    "ai_ml_engineer": [
        {"skill_id": "embedded_c_firmware", "bridge_label": "Embedded C & firmware → model serving", "rationale": "Deterministic firmware logic and memory discipline transfer to low-latency inference and MLOps services."},
        {"skill_id": "vlsi_hardware_design", "bridge_label": "RTL pipelines → ML dataflow design", "rationale": "Pipelining, coverage, and timing reasoning transfer to feature pipelines and GPU dataflow optimization."},
        {"skill_id": "engineering_simulation", "bridge_label": "MATLAB/Simulink → numerical ML", "rationale": "Numerical modeling, sensitivity analysis, and validation transfer to experiment design and model evaluation."},
        {"skill_id": "iot_robotics", "bridge_label": "Sensor telemetry → ML feature streams", "rationale": "Sensor fusion and telemetry handling transfer to real-time feature engineering and drift monitoring."},
    ],
    "fullstack_dev": [
        {"skill_id": "embedded_c_firmware", "bridge_label": "Firmware C → typed backend services", "rationale": "Manual memory and interface reasoning transfers to TypeScript service contracts and API boundaries."},
        {"skill_id": "vlsi_hardware_design", "bridge_label": "RTL state machines → frontend state", "rationale": "Explicit state-machine design transfers to predictable UI state and API lifecycle handling."},
        {"skill_id": "cad_bim_modeling", "bridge_label": "BIM data models → relational schemas", "rationale": "Entity relationships, versioning, and coordination transfer to SQL schema and UI data modeling."},
        {"skill_id": "qa_test_automation", "bridge_label": "Test automation → full-stack quality", "rationale": "Risk-based test design and stable automation transfer directly into full-stack integration testing."},
    ],
    "backend_distributed": [
        {"skill_id": "embedded_c_firmware", "bridge_label": "Interrupt/DMA → async backpressure", "rationale": "Bounded-latency concurrency thinking transfers to queues, backpressure, and graceful degradation."},
        {"skill_id": "industrial_automation", "bridge_label": "SCADA interlocks → service isolation", "rationale": "Fail-safe interlock design transfers to circuit breakers, idempotency, and failure isolation."},
        {"skill_id": "qa_test_automation", "bridge_label": "Automation suites → contract testing", "rationale": "Deterministic test fixtures and CI reporting transfer to distributed contract and chaos testing."},
    ],
    "data_analyst": [
        {"skill_id": "business_analytics", "bridge_label": "Finance/ops metrics → product analytics", "rationale": "Forecast, variance, and unit-economics reasoning transfer directly to product KPI definition."},
        {"skill_id": "engineering_simulation", "bridge_label": "Engineering modeling → experiment design", "rationale": "Sensitivity analysis and validation discipline transfer to statistical experiment design."},
        {"skill_id": "cad_bim_modeling", "bridge_label": "BIM quantities → dimensional modeling", "rationale": "Hierarchical quantity structures transfer to conformed dimensions and warehouse modeling."},
    ],
    "cloud_backend_engineer": [
        {"skill_id": "embedded_c_firmware", "bridge_label": "Device constraints → edge/cloud runtime", "rationale": "Resource-constrained execution transfers to cost, latency, and autoscaling tradeoffs."},
        {"skill_id": "iot_robotics", "bridge_label": "Device fleets → cloud orchestration", "rationale": "Fleet telemetry and OTA rollout experience transfers to Kubernetes rollout and observability."},
        {"skill_id": "industrial_automation", "bridge_label": "Control loops → SLO automation", "rationale": "PID-style feedback and interlocks transfer to autoscaling policies and alerting thresholds."},
    ],
    "python_backend_dev": [
        {"skill_id": "engineering_simulation", "bridge_label": "MATLAB scripting → Python services", "rationale": "Numerical scripting and validation habits transfer to typed Python data services and tests."},
        {"skill_id": "cad_bim_modeling", "bridge_label": "BIM entities → relational data models", "rationale": "Domain entity modeling transfers to normalized schemas and ETL contracts."},
        {"skill_id": "business_analytics", "bridge_label": "Ops analysis → domain APIs", "rationale": "Stakeholder metric definitions transfer to well-scoped API resources and validation rules."},
        {"skill_id": "qa_test_automation", "bridge_label": "QA rigor → API test suites", "rationale": "Edge-case and regression thinking transfers to pytest and integration coverage."},
    ],
    "bim_construction_tech": [
        {"skill_id": "industrial_automation", "bridge_label": "Site controls → construction automation", "rationale": "Commissioning and interlock logic transfer to construction-tech workflow automation."},
        {"skill_id": "business_analytics", "bridge_label": "Cost variance → construction analytics", "rationale": "Forecast and variance analysis transfer to project controls dashboards."},
        {"skill_id": "sql_databases", "bridge_label": "Reports → BIM data warehouse", "rationale": "Relational reporting transfers to BIM element databases and versioned model metadata."},
    ],
    "simulation_devops": [
        {"skill_id": "cad_bim_modeling", "bridge_label": "CAD models → simulation pipelines", "rationale": "Parametric model management transfers to automated geometry and CAE pipeline inputs."},
        {"skill_id": "embedded_c_firmware", "bridge_label": "Firmware constraints → automation", "rationale": "Hardware-in-the-loop debugging transfers to test benches and deployment automation."},
        {"skill_id": "system_design_caching", "bridge_label": "Systems thinking → platform design", "rationale": "Failure-mode reasoning transfers to resilient CI runners and infrastructure design."},
    ],
    "product_data_engineer": [
        {"skill_id": "business_analytics", "bridge_label": "Business metrics → data contracts", "rationale": "Unit economics and KPI definitions transfer to tested, governed data models."},
        {"skill_id": "engineering_simulation", "bridge_label": "Simulation data → pipeline design", "rationale": "High-volume model outputs transfer to partitioning and incremental pipeline design."},
        {"skill_id": "qa_test_automation", "bridge_label": "QA discipline → data quality tests", "rationale": "Regression and edge-case testing transfer to freshness and schema contracts."},
    ],
    "sdet_automation": [
        {"skill_id": "industrial_automation", "bridge_label": "Interlock testing → safety-critical QA", "rationale": "Fail-safe verification transfers to high-risk regression and integration coverage."},
        {"skill_id": "embedded_c_firmware", "bridge_label": "Hardware bring-up → device QA", "rationale": "Firmware debugging transfers to hardware-in-the-loop and device automation testing."},
        {"skill_id": "business_analytics", "bridge_label": "Ops process → risk-based test plans", "rationale": "Process mapping and KPI thinking transfer to risk-based coverage prioritization."},
    ],
    "edge_software_dev": [
        {"skill_id": "industrial_automation", "bridge_label": "PLC/SCADA → edge orchestration", "rationale": "Control-system telemetry transfers to edge service supervision and remote commands."},
        {"skill_id": "engineering_simulation", "bridge_label": "Simulation → digital twins", "rationale": "Physical modeling transfers to edge digital-twin services and anomaly detection."},
        {"skill_id": "vlsi_hardware_design", "bridge_label": "RTL → edge acceleration", "rationale": "Hardware pipeline reasoning transfers to accelerator-aware edge deployment."},
    ],
}
