"""Adaptive diagnostic question bank covering every skill in SKILL_TAXONOMY."""

from __future__ import annotations

from typing import Dict, List


DIAGNOSTIC_BANK: Dict[str, List[Dict[str, object]]] = {
    "python": [
        {
            "question_id": "py_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "You have a function processing 500,000 log dictionaries in Python and returning only error messages. "
                "Why might a generator expression be preferred over building an intermediate list, and how would you add "
                "type annotations and a pytest unit test for edge cases?"
            ),
            "expected_concepts": [
                {"label": "Lazy memory efficiency", "terms": ["generator", "lazy", "memory", "yield", "stream", "iterator"], "weight": 0.35},
                {"label": "Type hints & signatures", "terms": ["type hint", "annotation", "iterator", "list", "str", "dict", "typing"], "weight": 0.30},
                {"label": "Pytest edge-case testing", "terms": ["pytest", "assert", "empty", "edge case", "fixture", "parametrize"], "weight": 0.35},
            ],
            "rubric_hints": ["Contrast O(n) list memory vs lazy iteration", "Specify input/return type annotations", "Mention empty input / malformed record tests in pytest"],
            "model_answer_outline": (
                "A generator yields items lazily one at a time instead of allocating a full intermediate list in memory, "
                "keeping memory O(1) when streaming 500k logs. Annotate the function with Iterator[str] or Iterable[dict[str, Any]] "
                "and test empty inputs, missing keys, and non-error records using pytest parametrize."
            ),
        },
        {
            "question_id": "py_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A Python service calls three external webhooks sequentially and takes 4.5 seconds per request. "
                "How would you refactor this with asyncio, bounded concurrency, and safe exception handling?"
            ),
            "expected_concepts": [
                {"label": "Concurrent async gather/TaskGroup", "terms": ["asyncio", "gather", "taskgroup", "httpx", "aiohttp", "concurrent", "await"], "weight": 0.35},
                {"label": "Bounded concurrency & timeouts", "terms": ["semaphore", "timeout", "limit", "pool", "rate", "backoff", "retry"], "weight": 0.35},
                {"label": "Partial failure handling", "terms": ["return_exceptions", "try", "except", "fallback", "exception"], "weight": 0.30},
            ],
            "rubric_hints": ["Use async HTTP client + asyncio.gather/TaskGroup", "Prevent unbounded fan-out with Semaphore + explicit timeouts", "Handle per-call failures cleanly"],
            "model_answer_outline": (
                "Replace blocking requests with an async HTTP client like httpx.AsyncClient and run calls concurrently using "
                "asyncio.gather or TaskGroup. Bound concurrency with asyncio.Semaphore, enforce per-request timeouts and retries, "
                "and pass return_exceptions=True or handle exceptions per task so one failed webhook does not crash the batch."
            ),
        },
        {
            "question_id": "py_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Explain why Python's GIL affects CPU-bound vs I/O-bound workloads differently, and design a hybrid "
                "architecture for a FastAPI service running heavy NumPy/tokenizer preprocessing alongside async I/O."
            ),
            "expected_concepts": [
                {"label": "GIL & workload distinction", "terms": ["gil", "cpu-bound", "io-bound", "thread", "release", "c extension"], "weight": 0.35},
                {"label": "Process pool / worker isolation", "terms": ["multiprocessing", "processpoolexecutor", "worker", "queue", "celery", "ray"], "weight": 0.35},
                {"label": "Event loop protection", "terms": ["event loop", "blocking", "run_in_executor", "offload", "latency"], "weight": 0.30},
            ],
            "rubric_hints": ["Explain GIL contention on Python bytecode vs I/O release", "Avoid blocking the asyncio event loop", "Offload CPU work to ProcessPoolExecutor or dedicated worker pool"],
            "model_answer_outline": (
                "The GIL serializes Python bytecode execution per process, hurting CPU-bound threads while I/O-bound threads or asyncio "
                "release it while waiting. Never run heavy CPU preprocessing on the FastAPI event loop; offload to a ProcessPoolExecutor "
                "via loop.run_in_executor or dedicated background workers while leveraging NumPy C extensions that release the GIL."
            ),
        },
    ],
    "sql_databases": [
        {
            "question_id": "sql_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "You need to find each customer's most recent order amount from an `orders(id, customer_id, amount, created_at)` table. "
                "How do you write this cleanly using a CTE and window function instead of a correlated subquery?"
            ),
            "expected_concepts": [
                {"label": "Window ranking function", "terms": ["row_number", "rank", "over", "partition by", "order by"], "weight": 0.40},
                {"label": "CTE structure & filtering", "terms": ["with", "cte", "rn = 1", "where", "desc"], "weight": 0.35},
                {"label": "Tie-breaking / performance", "terms": ["tie", "index", "created_at", "id", "scan"], "weight": 0.25},
            ],
            "rubric_hints": ["PARTITION BY customer_id ORDER BY created_at DESC", "Wrap in a CTE and filter rn = 1", "Mention deterministic tie-breaker on id"],
            "model_answer_outline": (
                "Use a CTE with ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn, "
                "then SELECT customer_id, amount FROM ranked_orders WHERE rn = 1. Adding id DESC breaks timestamp ties deterministically "
                "and indexing (customer_id, created_at DESC) accelerates lookup."
            ),
        },
        {
            "question_id": "sql_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A PostgreSQL query filtering on `(status, created_at)` with `ORDER BY created_at DESC` has slowed down to 3 seconds. "
                "How do you diagnose the bottleneck and design an effective composite index?"
            ),
            "expected_concepts": [
                {"label": "EXPLAIN ANALYZE diagnosis", "terms": ["explain", "analyze", "seq scan", "index scan", "buffers", "cost"], "weight": 0.35},
                {"label": "Composite index column order", "terms": ["composite", "status", "created_at", "leftmost", "equality", "range"], "weight": 0.40},
                {"label": "Partial / covering index tradeoffs", "terms": ["partial", "include", "write", "overhead", "selectivity"], "weight": 0.25},
            ],
            "rubric_hints": ["Inspect EXPLAIN (ANALYZE, BUFFERS) for Seq Scan", "Place equality column status before range/sort column created_at", "Note write amplification or partial index options"],
            "model_answer_outline": (
                "Run EXPLAIN (ANALYZE, BUFFERS) to verify whether PostgreSQL is doing a Sequential Scan or sorting in memory. "
                "Create a composite B-tree index ON table(status, created_at DESC) putting the equality predicate first so the index "
                "supports both filtering and sorted scans. Consider a partial index if one status dominates, balancing write overhead."
            ),
        },
        {
            "question_id": "sql_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Two concurrent checkout workers try to decrement inventory for the last item in stock. "
                "How do you prevent overselling in PostgreSQL using transactions, locking, or isolation levels?"
            ),
            "expected_concepts": [
                {"label": "Row-level locking or atomic update", "terms": ["for update", "atomic", "where stock > 0", "lock", "select"], "weight": 0.40},
                {"label": "Isolation & constraints", "terms": ["serializable", "repeatable read", "check constraint", "acid", "transaction"], "weight": 0.35},
                {"label": "Deadlock & retry handling", "terms": ["deadlock", "retry", "rollback", "conflict", "order"], "weight": 0.25},
            ],
            "rubric_hints": ["Use atomic conditional UPDATE or SELECT ... FOR UPDATE", "Backstop with CHECK (stock >= 0) constraint", "Discuss serialization conflict retries or lock ordering"],
            "model_answer_outline": (
                "Wrap the decrement in a transaction using an atomic UPDATE products SET stock = stock - 1 WHERE id = $1 AND stock >= $2 RETURNING stock, "
                "or lock the row with SELECT ... FOR UPDATE. Enforce CHECK (stock >= 0) at the schema level, lock multiple SKUs in consistent ID order "
                "to prevent deadlocks, and retry serialization failures if using SERIALIZABLE isolation."
            ),
        },
    ],
    "data_wrangling": [
        {
            "question_id": "dw_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "You load a 2M-row CSV with messy date strings, duplicate user events, and missing `revenue` values. "
                "Walk through your Pandas cleaning steps before feeding the data into downstream modeling."
            ),
            "expected_concepts": [
                {"label": "Schema & datetime parsing", "terms": ["to_datetime", "dtype", "errors", "coerce", "parse"], "weight": 0.30},
                {"label": "Deduplication & null strategy", "terms": ["drop_duplicates", "fillna", "isna", "missing", "impute", "subset"], "weight": 0.40},
                {"label": "Domain validation & sanity checks", "terms": ["outlier", "negative", "assert", "describe", "shape"], "weight": 0.30},
            ],
            "rubric_hints": ["Coerce datetimes and inspect dtypes", "Deduplicate on natural event keys", "Distinguish zero vs true missing revenue before imputing"],
            "model_answer_outline": (
                "Enforce explicit dtypes and parse timestamps with pd.to_datetime(errors='coerce'). Deduplicate on (user_id, event_id, timestamp), "
                "inspect missingness patterns to decide whether missing revenue means 0 or requires domain-specific imputation, and validate ranges."
            ),
        },
        {
            "question_id": "dw_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Why is `df.iterrows()` slow on large DataFrames, and how would you rewrite a conditional row-wise feature "
                "computation using vectorized NumPy/Pandas operations?"
            ),
            "expected_concepts": [
                {"label": "Row-loop overhead explanation", "terms": ["iterrows", "python loop", "series", "overhead", "boxing", "slow"], "weight": 0.35},
                {"label": "Vectorized alternatives", "terms": ["np.where", "np.select", "vectorized", "boolean mask", "loc", "simd"], "weight": 0.40},
                {"label": "Memory / Parquet / Polars awareness", "terms": ["parquet", "categorical", "memory", "polars", "dtype"], "weight": 0.25},
            ],
            "rubric_hints": ["Explain Series creation per row in iterrows", "Use np.where / np.select / boolean masks", "Mention memory optimization via categoricals or Parquet"],
            "model_answer_outline": (
                "iterrows() constructs a new Pandas Series object on every row in a Python loop, bypassing C-level array execution. "
                "Replace it with vectorized boolean masking, df.loc, np.where, or np.select operating directly on contiguous NumPy arrays, "
                "and cast low-cardinality strings to category or use Parquet for faster I/O."
            ),
        },
        {
            "question_id": "dw_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "You are building rolling 7-day user spend features from timestamped transactions for churn modeling. "
                "How do you compute these aggregations without introducing temporal target leakage?"
            ),
            "expected_concepts": [
                {"label": "Point-in-time / closed-left window", "terms": ["point-in-time", "leakage", "future", "shift", "closed", "asof", "cutoff"], "weight": 0.45},
                {"label": "Grouped time-aware rolling", "terms": ["groupby", "rolling", "7d", "sort", "timestamp"], "weight": 0.30},
                {"label": "Validation split alignment", "terms": ["time split", "out-of-time", "train", "validation"], "weight": 0.25},
            ],
            "rubric_hints": ["Sort by timestamp and exclude the prediction timestamp/future events", "Use closed='left' or merge_asof", "Pair with chronological train/test splits"],
            "model_answer_outline": (
                "Sort events chronologically per user and compute rolling 7-day windows strictly up to the feature cutoff using closed='left' "
                "or pd.merge_asof(..., direction='backward', allow_exact_matches=False) so future outcomes never leak into past features, "
                "and evaluate using out-of-time validation splits."
            ),
        },
    ],
    "statistics_experimentation": [
        {
            "question_id": "stat_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Your A/B test on a checkout button shows p = 0.03 after 2 days with only 400 users per variant. "
                "Why shouldn't you ship immediately based solely on p < 0.05?"
            ),
            "expected_concepts": [
                {"label": "Peeking / multiple testing inflation", "terms": ["peeking", "false positive", "alpha", "early stopping", "sequential"], "weight": 0.35},
                {"label": "Statistical power & sample size", "terms": ["power", "sample size", "mde", "underpowered", "effect size"], "weight": 0.35},
                {"label": "Novelty & weekday bias", "terms": ["novelty", "day of week", "seasonality", "confidence interval", "practical"], "weight": 0.30},
            ],
            "rubric_hints": ["Warn against peeking / alpha inflation", "Mention underpowered sample size & MDE", "Account for novelty and full weekly cycle"],
            "model_answer_outline": (
                "Checking p-values early ('peeking') inflates the false-positive rate above 5%, and small underpowered samples "
                "exaggerate effect sizes (winner's curse). Run to the pre-computed sample size from power analysis covering at least "
                "one full weekly cycle and check confidence intervals plus guardrail metrics."
            ),
        },
        {
            "question_id": "stat_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Before analyzing an A/B experiment, you observe 52.5% of users in Treatment and 47.5% in Control on a 50/50 split. "
                "What is this issue called, why does it invalidate results, and how do you debug it?"
            ),
            "expected_concepts": [
                {"label": "Sample Ratio Mismatch (SRM)", "terms": ["srm", "sample ratio mismatch", "chi-square", "randomization"], "weight": 0.40},
                {"label": "Selection bias invalidation", "terms": ["bias", "invalid", "bot", "redirect", "dropout", "telemetry"], "weight": 0.35},
                {"label": "Root-cause segmentation", "terms": ["browser", "platform", "ios", "android", "logging", "bucketing"], "weight": 0.25},
            ],
            "rubric_hints": ["Identify Sample Ratio Mismatch (SRM) via chi-square test", "Explain broken randomization / differential attrition", "Debug by slicing device, browser, and assignment logs"],
            "model_answer_outline": (
                "This is Sample Ratio Mismatch (SRM), confirmed with a chi-square goodness-of-fit test. It invalidates causal inference "
                "because the treatment and control groups are no longer comparable—often caused by client-side redirect drops, bot filtering, "
                "or telemetry bugs. Segment assignment counts by platform, browser, and geography to isolate the pipeline defect."
            ),
        },
        {
            "question_id": "stat_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Your experiment metric (revenue per user) has extreme right-skewed outliers and high variance. "
                "How can CUPED or variance-reduction techniques help, and when would you still use non-parametric or clustered SEs?"
            ),
            "expected_concepts": [
                {"label": "CUPED pre-experiment covariates", "terms": ["cuped", "pre-experiment", "covariate", "variance", "correlation", "theta"], "weight": 0.40},
                {"label": "Outlier / heavy-tail handling", "terms": ["winsorize", "cap", "skew", "bootstrap", "mann-whitney", "permutation"], "weight": 0.30},
                {"label": "Unit of randomization / clustering", "terms": ["cluster", "delta method", "user-level", "session", "independence"], "weight": 0.30},
            ],
            "rubric_hints": ["Explain CUPED subtracting correlated pre-period metrics", "Mention capping/winsorization or bootstrap for heavy tails", "Note clustered/delta-method SEs if metric denominator differs from randomization unit"],
            "model_answer_outline": (
                "CUPED reduces variance without bias by adjusting the post-metric using correlated pre-experiment user behavior "
                "(Y_cuped = Y - theta*(X - E[X])), shrinking required sample size. For heavy tails, combine with pre-specified capping "
                "or bootstrap/permutation tests, and use cluster-robust or delta-method standard errors when analyzing session-level ratios under user randomization."
            ),
        },
    ],
    "machine_learning": [
        {
            "question_id": "ml_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "You are predicting fraud on a dataset where only 0.8% of transactions are fraudulent. "
                "Why is accuracy misleading here, and how do you structure your scikit-learn Pipeline and evaluation?"
            ),
            "expected_concepts": [
                {"label": "Class imbalance & metrics", "terms": ["precision", "recall", "pr-auc", "f1", "imbalance", "accuracy", "baseline"], "weight": 0.40},
                {"label": "Leakage-free Pipeline", "terms": ["pipeline", "columntransformer", "fit_transform", "leakage", "split"], "weight": 0.35},
                {"label": "Cost-sensitive thresholding", "terms": ["threshold", "class_weight", "stratified", "calibration"], "weight": 0.25},
            ],
            "rubric_hints": ["Explain 99.2% trivial accuracy trap", "Use PR-AUC, precision/recall, and stratified splits", "Wrap scalers/encoders in sklearn Pipeline"],
            "model_answer_outline": (
                "A dummy model predicting 'not fraud' gets 99.2% accuracy while catching zero fraud. Use StratifiedKFold, "
                "evaluate PR-AUC, precision, and recall at business-cost thresholds, apply class_weight='balanced' if helpful, "
                "and put imputers/scalers inside a scikit-learn Pipeline fit only on training folds to prevent leakage."
            ),
        },
        {
            "question_id": "ml_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A gradient-boosted tree model achieves 0.96 ROC-AUC in cross-validation but drops to 0.71 in production. "
                "Walk through the most likely causes of this generalization gap and how you systematically isolate them."
            ),
            "expected_concepts": [
                {"label": "Target/temporal leakage check", "terms": ["leakage", "target", "future", "time", "out-of-time"], "weight": 0.35},
                {"label": "Train-serving skew / drift", "terms": ["skew", "drift", "preprocessing", "distribution", "null", "schema"], "weight": 0.35},
                {"label": "Diagnostic slicing & feature importance", "terms": ["feature importance", "shap", "slice", "adversarial validation"], "weight": 0.30},
            ],
            "rubric_hints": ["Check temporal leakage from random CV vs time split", "Check train-serving feature transformation skew", "Use adversarial validation or feature drift checks"],
            "model_answer_outline": (
                "First verify whether random K-fold leaked future correlations that an out-of-time split catches. Next audit train-serving "
                "skew (different imputation, timezone, or join logic in prod) and run adversarial validation between train and production "
                "features alongside SHAP/feature drift inspection to isolate broken features."
            ),
        },
        {
            "question_id": "ml_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Your downstream risk engine multiplies predicted probability by transaction value to compute expected loss. "
                "Why might raw XGBoost or Random Forest probabilities distort expected loss, and how do you calibrate and validate them?"
            ),
            "expected_concepts": [
                {"label": "Probability calibration need", "terms": ["calibration", "calibrated", "sigmoid", "isotonic", "platt", "overconfident"], "weight": 0.40},
                {"label": "Calibration evaluation metrics", "terms": ["brier", "log loss", "reliability", "ece", "calibration curve"], "weight": 0.35},
                {"label": "Out-of-fold / holdout calibration", "terms": ["holdout", "cross-validation", "prefit", "leakage"], "weight": 0.25},
            ],
            "rubric_hints": ["Explain uncalibrated/distorted probabilities under sampling or boosting", "Use Platt scaling or Isotonic regression on holdout data", "Verify with Brier score, log loss, and reliability diagram"],
            "model_answer_outline": (
                "Tree ensembles or reweighted models can produce distorted probabilities (e.g., pushed away from 0/1 or shifted by resampling), "
                "biasing expected-value multiplication. Fit CalibratedClassifierCV (Platt sigmoid for smaller sets, isotonic for larger holdouts) "
                "on an unseen calibration split and validate with Brier score, log loss, and reliability curves."
            ),
        },
    ],
    "deep_learning": [
        {
            "question_id": "dl_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "In a PyTorch training loop, why must you call `optimizer.zero_grad()` each step, and what happens if you "
                "forget `model.eval()` and `torch.no_grad()` during validation?"
            ),
            "expected_concepts": [
                {"label": "Gradient accumulation behavior", "terms": ["zero_grad", "accumulate", "sum", "backward", "step"], "weight": 0.35},
                {"label": "Dropout & BatchNorm eval mode", "terms": ["eval", "dropout", "batchnorm", "running", "deterministic"], "weight": 0.35},
                {"label": "no_grad memory & speed", "terms": ["no_grad", "autograd", "graph", "memory", "vram"], "weight": 0.30},
            ],
            "rubric_hints": ["PyTorch accumulates gradients by default", "model.eval() disables dropout and freezes BatchNorm running stats", "torch.no_grad() skips autograd graph storage"],
            "model_answer_outline": (
                "PyTorch accumulates `.grad` buffers across `.backward()` calls, so `optimizer.zero_grad()` prevents summing gradients from prior batches. "
                "`model.eval()` switches Dropout off and makes BatchNorm use running statistics instead of batch stats, while `torch.no_grad()` "
                "disables autograd graph tracking to cut validation memory and speed up inference."
            ),
        },
        {
            "question_id": "dl_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "You are fine-tuning a pretrained transformer classifier on 4,000 domain-specific support tickets on a single 16GB GPU. "
                "How do you configure optimization, memory efficiency, and overfitting prevention?"
            ),
            "expected_concepts": [
                {"label": "Differential LR, warmup & AdamW", "terms": ["adamw", "warmup", "learning rate", "scheduler", "weight decay", "lora"], "weight": 0.35},
                {"label": "Mixed precision & grad accum", "terms": ["amp", "fp16", "bf16", "mixed precision", "gradient accumulation", "batch"], "weight": 0.35},
                {"label": "Regularization & early stopping", "terms": ["early stopping", "dropout", "clip", "freeze", "validation"], "weight": 0.30},
            ],
            "rubric_hints": ["Use AdamW with low LR (e.g. 2e-5) + warmup", "Use mixed precision (bf16/fp16) + gradient accumulation / LoRA", "Prevent overfitting with weight decay and early stopping"],
            "model_answer_outline": (
                "Use AdamW with weight decay, a small learning rate with linear warmup and cosine decay (or LoRA/PEFT adapters), "
                "automatic mixed precision (bf16/fp16) plus gradient accumulation to fit larger effective batches in 16GB VRAM, "
                "and gradient clipping with early stopping on validation loss."
            ),
        },
        {
            "question_id": "dl_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "During deep transformer training, loss spikes to NaN around step 1,200. Describe a systematic debugging checklist "
                "covering numerical stability, attention scaling, and data/gradient diagnostics."
            ),
            "expected_concepts": [
                {"label": "FP16 overflow / BF16 & GradScaler", "terms": ["fp16", "bf16", "overflow", "gradscaler", "nan", "precision"], "weight": 0.35},
                {"label": "Gradient norm clipping & LR", "terms": ["clip_grad_norm", "exploding", "warmup", "learning rate", "norm"], "weight": 0.35},
                {"label": "Data / loss sanitization", "terms": ["mask", "padding", "log", "zero", "anomaly", "detect_anomaly"], "weight": 0.30},
            ],
            "rubric_hints": ["Check fp16 underflow/overflow vs bf16", "Inspect gradient norms & add clip_grad_norm_", "Audit bad batches, attention masks, or log(0) in loss"],
            "model_answer_outline": (
                "Check fp16 overflow (switch to bf16 or verify GradScaler), log pre-clip gradient norms and enforce clip_grad_norm_(1.0) "
                "with sufficient LR warmup, and inspect the exact step-1200 batch for NaN inputs, all-masked padding tokens causing softmax NaNs, "
                "or unguarded log/division operations using torch.autograd.detect_anomaly."
            ),
        },
    ],
    "llm_rag_systems": [
        {
            "question_id": "rag_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Users complain your RAG chatbot misses exact product SKU codes and gives generic answers. "
                "How do chunking, hybrid retrieval, and citation grounding fix this?"
            ),
            "expected_concepts": [
                {"label": "Hybrid dense + lexical retrieval", "terms": ["bm25", "hybrid", "keyword", "lexical", "dense", "exact"], "weight": 0.40},
                {"label": "Structure-aware chunking", "terms": ["chunk", "overlap", "heading", "metadata", "context"], "weight": 0.30},
                {"label": "Grounded prompting & citations", "terms": ["citation", "source", "context", "refuse", "hallucination"], "weight": 0.30},
            ],
            "rubric_hints": ["Combine dense embeddings with BM25 for exact SKUs", "Preserve section boundaries & metadata in chunks", "Instruct model to cite chunk IDs or abstain if missing"],
            "model_answer_outline": (
                "Dense embeddings often blur exact SKU identifiers, so combine vector search with BM25 lexical search (hybrid retrieval). "
                "Split documents along semantic headings with overlap and metadata, and prompt the LLM to answer strictly from retrieved chunks "
                "with inline citations or abstain when evidence is absent."
            ),
        },
        {
            "question_id": "rag_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Design an automated offline evaluation pipeline for a RAG assistant before shipping prompt or embedding changes."
            ),
            "expected_concepts": [
                {"label": "Retrieval metrics (Recall@k, MRR)", "terms": ["recall", "mrr", "ndcg", "precision", "retrieval", "hit rate"], "weight": 0.35},
                {"label": "Generation faithfulness & relevance", "terms": ["faithfulness", "groundedness", "relevance", "hallucination", "judge", "golden"], "weight": 0.40},
                {"label": "Regression dataset & latency/cost", "terms": ["golden", "benchmark", "regression", "latency", "cost", "ci"], "weight": 0.25},
            ],
            "rubric_hints": ["Separate retrieval metrics from generation metrics", "Measure faithfulness/groundedness on a golden Q&A set", "Track latency and token cost regressions"],
            "model_answer_outline": (
                "Maintain a curated golden dataset of queries, expected source docs, and reference answers. Evaluate retrieval independently "
                "using Recall@k and MRR/nDCG, evaluate generation for faithfulness (claim support against context) and answer correctness via "
                "deterministic checks plus LLM-as-judge rubrics, and gate releases on quality, latency, and cost thresholds."
            ),
        },
        {
            "question_id": "rag_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Your multi-tenant enterprise RAG system has 40M chunks and strict document-level ACL permissions. "
                "How do you enforce access control without leaking unauthorized context and keep p95 retrieval under 150ms?"
            ),
            "expected_concepts": [
                {"label": "Pre-filtering ACLs in index", "terms": ["pre-filter", "acl", "permission", "metadata", "tenant", "leak"], "weight": 0.40},
                {"label": "Two-stage retrieve & rerank", "terms": ["rerank", "cross-encoder", "hnsw", "quantization", "bi-encoder"], "weight": 0.35},
                {"label": "Security isolation & post-check", "terms": ["post-filter", "auth", "token", "verify", "cache"], "weight": 0.25},
            ],
            "rubric_hints": ["Never rely solely on post-filtering top-k results", "Apply tenant/ACL metadata pre-filtering or per-tenant partitions", "Use fast ANN + quantized embeddings + small cross-encoder rerank"],
            "model_answer_outline": (
                "Never post-filter after top-k ANN search because unauthorized chunks crowd out permitted ones or risk leaking into prompts. "
                "Enforce tenant isolation and ACL pre-filtering at query time using indexed metadata bitmaps/partitions, keep p95 <150ms "
                "via HNSW with scalar/PQ quantization, and rerank only top-25 authorized candidates with a lightweight cross-encoder."
            ),
        },
    ],
    "mlops_deployment": [
        {
            "question_id": "mlops_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "You trained a model in a notebook and saved `model.pkl`. What breaks if you just drop it into a FastAPI route, "
                "and how should artifacts and preprocessing be packaged properly?"
            ),
            "expected_concepts": [
                {"label": "Artifact & preprocessor bundling", "terms": ["pipeline", "preprocessor", "scaler", "version", "registry", "mlflow"], "weight": 0.40},
                {"label": "Environment & dependency pinning", "terms": ["version", "dependencies", "docker", "reproducible", "pickle", "onnx"], "weight": 0.30},
                {"label": "Startup loading & schema checks", "terms": ["startup", "lifespan", "pydantic", "schema", "validate"], "weight": 0.30},
            ],
            "rubric_hints": ["Bundle preprocessing + model + feature schema together", "Load model once at app startup, not per request", "Pin environment & log artifact metadata"],
            "model_answer_outline": (
                "Loading per request kills latency, mismatched scikit-learn/Python versions break pickle deserialization, and separate preprocessing "
                "causes train-serving skew. Bundle the full Pipeline + schema contract in a versioned registry (e.g., MLflow) or ONNX, "
                "pin dependencies in Docker, and load the model once during FastAPI lifespan startup."
            ),
        },
        {
            "question_id": "mlops_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Ground-truth labels for your fraud or credit model arrive 30 days late. How do you monitor model health in the interim "
                "and safely roll out a newly retrained candidate?"
            ),
            "expected_concepts": [
                {"label": "Feature & prediction drift metrics", "terms": ["drift", "psi", "ks", "kl", "prediction", "distribution", "null"], "weight": 0.40},
                {"label": "Shadow / canary deployment", "terms": ["shadow", "canary", "rollback", "traffic", "a/b"], "weight": 0.35},
                {"label": "Proxy metrics & alerting", "terms": ["proxy", "latency", "confidence", "alert", "slo"], "weight": 0.25},
            ],
            "rubric_hints": ["Track input feature drift (PSI/KS) and prediction score drift", "Use shadow or canary rollout before 100% traffic", "Monitor short-term proxy signals & latency SLOs"],
            "model_answer_outline": (
                "Because labels lag, monitor schema integrity, missingness spikes, feature covariate drift (PSI / KS test), and prediction score "
                "distribution shifts plus short-horizon business proxies. Deploy the retrained model in shadow mode first to compare outputs "
                "on live traffic, then promote via a small canary with automated rollback."
            ),
        },
        {
            "question_id": "mlops_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "An embedding + reranker service has 220ms p95 latency on GPU at 40 RPS, exceeding your 80ms budget. "
                "Detail concrete serving optimizations to hit the SLA without degrading accuracy."
            ),
            "expected_concepts": [
                {"label": "Dynamic batching & async workers", "terms": ["dynamic batching", "batch", "triton", "queue", "throughput"], "weight": 0.35},
                {"label": "Compilation & quantization", "terms": ["onnx", "tensorrt", "fp16", "int8", "quantization", "compile"], "weight": 0.35},
                {"label": "Caching & token length bounding", "terms": ["cache", "redis", "padding", "truncation", "length"], "weight": 0.30},
            ],
            "rubric_hints": ["Export to ONNX Runtime / TensorRT with FP16", "Enable micro-batching / dynamic batching", "Cache hot query embeddings and sort/pad by sequence length"],
            "model_answer_outline": (
                "Export models to ONNX Runtime or TensorRT in FP16 (with INT8 validation if needed), enable dynamic micro-batching with tight "
                "max-wait windows, bucket/pad sequences dynamically rather than to 512 tokens, and cache frequent query embeddings in Redis."
            ),
        },
    ],
    "api_backend": [
        {
            "question_id": "api_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Design a REST endpoint `GET /api/v1/projects` that supports filtering, sorting, and pagination for 100,000 rows, "
                "plus proper HTTP error responses on invalid parameters."
            ),
            "expected_concepts": [
                {"label": "Pagination & bounded limits", "terms": ["pagination", "limit", "offset", "cursor", "page", "max"], "weight": 0.40},
                {"label": "Schema validation & status codes", "terms": ["pydantic", "400", "422", "validation", "status code"], "weight": 0.35},
                {"label": "Consistent response envelope", "terms": ["total", "next_cursor", "items", "sort", "filter"], "weight": 0.25},
            ],
            "rubric_hints": ["Cap page size and support cursor or offset pagination", "Validate query params and return 400/422 with structured errors", "Return pagination metadata"],
            "model_answer_outline": (
                "Validate query params (status, sort_by, limit capped at 100, cursor/offset) via Pydantic or FastAPI Query validators, "
                "returning 422/400 with structured error details on invalid fields. Prefer cursor pagination for deep pages and return `{items, next_cursor}`."
            ),
        },
        {
            "question_id": "api_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A client retries `POST /api/v1/payments/charge` after a network timeout, risking duplicate charges. "
                "How do you implement idempotency end-to-end?"
            ),
            "expected_concepts": [
                {"label": "Idempotency key header & storage", "terms": ["idempotency-key", "idempotency", "unique", "header", "key", "redis", "database"], "weight": 0.40},
                {"label": "Payload hash & conflict check", "terms": ["hash", "payload", "409", "422", "mismatch", "in-progress"], "weight": 0.30},
                {"label": "Atomic lock / cached response", "terms": ["atomic", "transaction", "replay", "cached", "ttl"], "weight": 0.30},
            ],
            "rubric_hints": ["Require Idempotency-Key header persisted atomically", "Check request body hash matches original key", "Replay stored response on retry"],
            "model_answer_outline": (
                "Have clients send a unique `Idempotency-Key` header. Atomically insert `(user_id, key, request_hash, status='processing')` "
                "in the database/Redis inside a transaction: if already completed and the payload hash matches, return the stored response; "
                "if the payload differs return 409/422; if still processing return 409/retry-after."
            ),
        },
        {
            "question_id": "api_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Your API triggers a 45-second report generation pipeline. Explain why keeping the HTTP request open is fragile, "
                "and design an async job + webhook/polling architecture with backpressure."
            ),
            "expected_concepts": [
                {"label": "202 Accepted + job queue", "terms": ["202", "accepted", "job_id", "queue", "worker", "async"], "weight": 0.35},
                {"label": "Status polling / SSE / webhook", "terms": ["poll", "webhook", "status", "sse", "retry-after", "hmac"], "weight": 0.35},
                {"label": "Backpressure & DLQ resilience", "terms": ["backpressure", "429", "dead letter", "dlq", "timeout", "idempotent"], "weight": 0.30},
            ],
            "rubric_hints": ["Return 202 Accepted with job_id and enqueue work", "Provide polling endpoint or signed webhook delivery", "Handle queue depth limits (429) and dead-letter retries"],
            "model_answer_outline": (
                "Long HTTP connections tie up worker slots and hit load-balancer timeouts. Enqueue the job and immediately return 202 Accepted "
                "with a `job_id` and status URL (or deliver HMAC-signed webhooks). Enforce bounded queue depth returning 429 + Retry-After under overload, "
                "and route exhausted retries to a dead-letter queue."
            ),
        },
    ],
    "auth_security": [
        {
            "question_id": "sec_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Why is storing passwords with SHA-256 insecure, and how should you store passwords and issue stateless JWTs safely?"
            ),
            "expected_concepts": [
                {"label": "Slow salted password hashing", "terms": ["argon2", "bcrypt", "salt", "slow", "brute force", "sha-256"], "weight": 0.40},
                {"label": "Short-lived JWT & signing", "terms": ["exp", "short-lived", "secret", "signature", "httponly", "cookie"], "weight": 0.35},
                {"label": "No sensitive data in JWT claims", "terms": ["payload", "base64", "encoded", "encrypted", "claims"], "weight": 0.25},
            ],
            "rubric_hints": ["Use Argon2id or bcrypt with per-user salts", "Remember JWT payloads are base64-encoded, not encrypted", "Keep JWT expiry short and store safely"],
            "model_answer_outline": (
                "SHA-256 is too fast on GPUs, enabling rapid brute-force attacks. Use Argon2id or bcrypt with unique per-user salts. "
                "Since JWT payloads are only base64url-encoded (readable by anyone), never put secrets inside claims; use short expirations "
                "and store tokens in HttpOnly, Secure, SameSite cookies when serving browsers."
            ),
        },
        {
            "question_id": "sec_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Compare OAuth 2.0 Authorization Code flow with PKCE vs Implicit flow for a React SPA, and explain how you enforce "
                "tenant-scoped RBAC on backend endpoints."
            ),
            "expected_concepts": [
                {"label": "PKCE code verifier security", "terms": ["pkce", "code_verifier", "code_challenge", "authorization code", "implicit", "fragment"], "weight": 0.40},
                {"label": "Server-side RBAC & tenant check", "terms": ["rbac", "tenant", "ownership", "idor", "middleware", "permission"], "weight": 0.35},
                {"label": "Refresh token rotation", "terms": ["refresh", "rotation", "revoke"], "weight": 0.25},
            ],
            "rubric_hints": ["Implicit exposes tokens in URL history; PKCE protects code exchange", "Enforce role AND resource/tenant ownership on every backend route", "Mention refresh token rotation"],
            "model_answer_outline": (
                "Implicit flow leaks access tokens in browser URL fragments and history. Authorization Code + PKCE uses a dynamic code_verifier/challenge "
                "so an intercepted auth code cannot be exchanged. On the backend, enforce both RBAC role checks and tenant/resource ownership checks "
                "to prevent IDOR vulnerabilities, paired with rotating refresh tokens."
            ),
        },
        {
            "question_id": "sec_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "A user's refresh token was stolen, and you also discover an SSRF risk where your backend fetches user-supplied webhook URLs. "
                "How do you mitigate both threats in production?"
            ),
            "expected_concepts": [
                {"label": "Refresh token family revocation", "terms": ["reuse detection", "revoke", "family", "rotation", "blacklist"], "weight": 0.35},
                {"label": "SSRF IP/DNS validation", "terms": ["ssrf", "private ip", "169.254", "metadata", "dns", "allowlist", "egress"], "weight": 0.40},
                {"label": "Redirect & protocol restrictions", "terms": ["redirect", "https", "timeout", "proxy"], "weight": 0.25},
            ],
            "rubric_hints": ["Detect refresh token reuse and revoke entire token family", "Block private/link-local IPs (169.254.169.254) after DNS resolution", "Disable HTTP redirects and enforce HTTPS egress proxy"],
            "model_answer_outline": (
                "Use refresh token rotation with reuse detection: if an already-rotated token is replayed, revoke the entire token family immediately. "
                "For SSRF, enforce HTTPS only, resolve DNS and block RFC1918/loopback/link-local IPs (like 169.254.169.254 metadata) right before connecting, "
                "disable automatic redirects, and route outbound webhooks through a restricted egress proxy."
            ),
        },
    ],
    "docker_containers": [
        {
            "question_id": "doc_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Your Python Docker image is 1.4GB and rebuilds all `pip install` packages every time you edit a single `.py` file. "
                "How do you fix both build speed and image size?"
            ),
            "expected_concepts": [
                {"label": "Layer caching order", "terms": ["copy", "requirements.txt", "layer", "cache", "before"], "weight": 0.40},
                {"label": "Slim base & multi-stage", "terms": ["slim", "multi-stage", "alpine", "no-cache-dir", "dockerignore"], "weight": 0.40},
                {"label": "Non-root user hygiene", "terms": ["non-root", "user", "uid"], "weight": 0.20},
            ],
            "rubric_hints": ["COPY requirements.txt and run pip install BEFORE copying app code", "Use python:3.12-slim + multi-stage build + .dockerignore", "Run as non-root USER"],
            "model_answer_outline": (
                "Copy `requirements.txt` and run `pip install --no-cache-dir` BEFORE `COPY . .` so code edits reuse the cached dependency layer. "
                "Use a `python:3.x-slim` base with a multi-stage build (compiling wheels in a builder stage), add `.dockerignore`, and run as a non-root USER."
            ),
        },
        {
            "question_id": "doc_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "In Docker Compose, your FastAPI container crashes on startup because Postgres isn't ready to accept connections yet, "
                "even with `depends_on`. How do you fix this cleanly?"
            ),
            "expected_concepts": [
                {"label": "Healthcheck + condition", "terms": ["healthcheck", "service_healthy", "condition", "pg_isready", "depends_on"], "weight": 0.45},
                {"label": "App-level retry resilience", "terms": ["retry", "backoff", "startup", "reconnect"], "weight": 0.30},
                {"label": "Named volumes & networks", "terms": ["volume", "network", "env"], "weight": 0.25},
            ],
            "rubric_hints": ["Plain depends_on only waits for container start, not DB readiness", "Add healthcheck (pg_isready) + condition: service_healthy", "Combine with startup retry/backoff in the app"],
            "model_answer_outline": (
                "Plain `depends_on` only waits for the container process to start, not Postgres readiness. Add a `healthcheck` using `pg_isready` "
                "on the db service and `depends_on: db: condition: service_healthy` on the API, plus exponential retry logic in app startup."
            ),
        },
        {
            "question_id": "doc_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Explain PID 1 signal handling inside Docker containers and why `uvicorn` or `node` may ignore `SIGTERM` during rolling deploys."
            ),
            "expected_concepts": [
                {"label": "Exec form vs shell form", "terms": ["exec form", "shell form", "pid 1", "sh -c", "sigterm", "graceful"], "weight": 0.45},
                {"label": "Zombie reaping / tini", "terms": ["tini", "init", "zombie", "sigkill", "stop_grace_period"], "weight": 0.30},
                {"label": "Connection draining", "terms": ["drain", "in-flight", "shutdown", "lifespan"], "weight": 0.25},
            ],
            "rubric_hints": ["Shell form spawns /bin/sh -c which may not forward SIGTERM", "Use JSON exec form ENTRYPOINT/CMD or tini (--init)", "Drain in-flight requests cleanly before SIGKILL"],
            "model_answer_outline": (
                "Using shell form (`CMD uvicorn ...`) runs `/bin/sh -c` as PID 1, which often fails to forward `SIGTERM` to the app, causing a 10s hang "
                "followed by `SIGKILL` and dropped requests. Use JSON exec form (`CMD [\"uvicorn\", ...]`) or `tini` to forward signals and reap zombies, "
                "and drain active requests in graceful shutdown hooks."
            ),
        },
    ],
    "cloud_kubernetes": [
        {
            "question_id": "k8s_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Explain the difference between a Kubernetes `readinessProbe` and `livenessProbe`, and what goes wrong if you "
                "point both at a heavy endpoint that queries the database."
            ),
            "expected_concepts": [
                {"label": "Readiness vs Liveness roles", "terms": ["readiness", "liveness", "traffic", "service", "restart", "kill"], "weight": 0.45},
                {"label": "Cascading DB failure risk", "terms": ["cascading", "database", "restart loop", "crashloop", "overload"], "weight": 0.35},
                {"label": "Lightweight health design", "terms": ["lightweight", "in-memory", "startupprobe"], "weight": 0.20},
            ],
            "rubric_hints": ["Readiness removes pod from Service endpoints; Liveness restarts the container", "DB outage + DB liveness probe causes cascading pod restarts", "Keep liveness lightweight"],
            "model_answer_outline": (
                "A failed readinessProbe removes the pod from Service load balancing; a failed livenessProbe restarts the container. "
                "If liveness queries the database, a temporary DB hiccup causes Kubernetes to kill and restart healthy pods in a cascading CrashLoopBackOff. "
                "Keep liveness local to process health and use readiness/startup probes carefully."
            ),
        },
        {
            "question_id": "k8s_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Your team manages AWS VPCs, RDS, and EKS via Terraform, and two engineers ran `terraform apply` at the same time. "
                "How should remote state, locking, and IAM least privilege be configured?"
            ),
            "expected_concepts": [
                {"label": "Remote state & locking", "terms": ["remote state", "s3", "dynamodb", "lock", "state", "conflict"], "weight": 0.40},
                {"label": "Least privilege & OIDC CI", "terms": ["iam", "least privilege", "oidc", "ci", "role", "secret"], "weight": 0.35},
                {"label": "Module & drift hygiene", "terms": ["plan", "module", "workspace", "drift", "encryption"], "weight": 0.25},
            ],
            "rubric_hints": ["Store encrypted state remotely (e.g., S3) with state locking", "Run terraform plan/apply in CI with short-lived OIDC roles", "Scope IAM permissions cleanly"],
            "model_answer_outline": (
                "Store Terraform state in an encrypted remote backend (e.g., S3 with native/DynamoDB locking) so concurrent runs fail safely instead of "
                "corrupting state. Gate `terraform plan` on PRs and `apply` in CI using short-lived OIDC-assumed IAM roles scoped to least privilege."
            ),
        },
        {
            "question_id": "k8s_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "During an EKS node upgrade and traffic surge, pods are getting OOMKilled and users see 502 errors during scale-down. "
                "How do you configure resource requests/limits, HPA, PDBs, and preStop hooks?"
            ),
            "expected_concepts": [
                {"label": "Requests/limits & OOM prevention", "terms": ["requests", "limits", "memory", "oomkilled", "qos"], "weight": 0.35},
                {"label": "PDB & graceful termination", "terms": ["poddisruptionbudget", "pdb", "prestop", "sleep", "endpoints", "502"], "weight": 0.35},
                {"label": "HPA & stabilization", "terms": ["hpa", "autoscaling", "stabilization", "metrics", "cpu"], "weight": 0.30},
            ],
            "rubric_hints": ["Set memory requests == limits (Guaranteed QoS) to avoid OOM surprises", "Add PodDisruptionBudget for voluntary node drains", "Add preStop sleep so kube-proxy/ALB deregisters before SIGTERM"],
            "model_answer_outline": (
                "Set realistic memory requests equal to limits so pods aren't overcommitted and OOMKilled on busy nodes. Define a PodDisruptionBudget "
                "(e.g., minAvailable) to protect capacity during node upgrades, add a `preStop` sleep (e.g., 5–10s) so load balancers stop routing "
                "before the process exits (eliminating 502s), and tune HPA stabilization windows."
            ),
        },
    ],
    "system_design_caching": [
        {
            "question_id": "sys_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Explain the cache-aside pattern with Redis in front of PostgreSQL, and what happens when a cached item expires "
                "under heavy traffic."
            ),
            "expected_concepts": [
                {"label": "Cache-aside read/write flow", "terms": ["cache-aside", "miss", "hit", "ttl", "invalidate", "populate"], "weight": 0.45},
                {"label": "Cache stampede / thundering herd", "terms": ["stampede", "thundering herd", "jitter", "lock", "singleflight"], "weight": 0.35},
                {"label": "Stale data tradeoff", "terms": ["stale", "eviction", "consistency"], "weight": 0.20},
            ],
            "rubric_hints": ["Read checks cache -> on miss reads DB -> writes cache with TTL", "Warn about cache stampede on hot-key expiration", "Mitigate with jittered TTLs or singleflight/mutex"],
            "model_answer_outline": (
                "In cache-aside, reads check Redis first; on a miss the app queries Postgres and populates Redis with a TTL, while writes update the DB "
                "and invalidate/delete the key. If a hot key expires under high concurrency, thousands of requests miss simultaneously (cache stampede), "
                "which you prevent via jittered TTLs, request coalescing (singleflight), or probabilistic early refresh."
            ),
        },
        {
            "question_id": "sys_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A downstream third-party enrichment API starts timing out for 30% of calls, threatening to exhaust your backend worker threads. "
                "How do you apply timeouts, circuit breakers, and queues?"
            ),
            "expected_concepts": [
                {"label": "Circuit breaker states", "terms": ["circuit breaker", "open", "half-open", "closed", "fail fast"], "weight": 0.40},
                {"label": "Bounded timeouts & jittered retries", "terms": ["timeout", "exponential backoff", "jitter", "retry"], "weight": 0.30},
                {"label": "Bulkhead / async fallback", "terms": ["bulkhead", "pool", "queue", "degrade", "fallback"], "weight": 0.30},
            ],
            "rubric_hints": ["Fail fast with a circuit breaker once error rate crosses threshold", "Isolate thread/connection pools (bulkhead)", "Add tight timeouts + exponential backoff with jitter"],
            "model_answer_outline": (
                "Enforce strict connect/read timeouts and isolate calls in a dedicated bulkhead pool so slow upstream I/O cannot starve core routes. "
                "Wrap calls in a circuit breaker (opening to fail fast or serve degraded/queued responses after an error threshold, then probing in half-open), "
                "and use exponential backoff with full jitter on idempotent retries."
            ),
        },
        {
            "question_id": "sys_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "You process 50k events/sec through Kafka into an analytics store. How do you design partitioning, consumer scaling, "
                "and exactly-once / idempotent sink writes?"
            ),
            "expected_concepts": [
                {"label": "Partition key & hot-shard avoidance", "terms": ["partition", "key", "ordering", "hot", "consumer group"], "weight": 0.35},
                {"label": "Idempotent consumer / upsert", "terms": ["idempotent", "at-least-once", "deduplicate", "upsert", "offset"], "weight": 0.35},
                {"label": "Backpressure & batching", "terms": ["batch", "lag", "backpressure", "dlq", "commit"], "weight": 0.30},
            ],
            "rubric_hints": ["Choose partition keys balancing ordering vs uniform throughput", "Consumer count <= partition count; batch writes", "Commit offsets only after idempotent/deduped sink writes"],
            "model_answer_outline": (
                "Choose a partition key (e.g., tenant_id + shard suffix if skewed) that preserves needed ordering without creating hot partitions, "
                "scaling consumer group instances up to the partition count. Batch writes to the sink, commit offsets only after durable persistence, "
                "and make sink writes idempotent (via event_id upsert/dedup) under at-least-once delivery."
            ),
        },
    ],
    "observability_cicd": [
        {
            "question_id": "obs_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Your backend prints plain-text `print()` logs and has no automated checks on pull requests. "
                "What should a clean CI pipeline and structured logging setup include?"
            ),
            "expected_concepts": [
                {"label": "Structured JSON logs + correlation ID", "terms": ["json", "structured", "request_id", "correlation", "level", "timestamp"], "weight": 0.40},
                {"label": "CI lint, test, build gates", "terms": ["lint", "test", "build", "pull request", "github actions", "fail"], "weight": 0.40},
                {"label": "Secret scanning / PII hygiene", "terms": ["pii", "secret", "redact", "token"], "weight": 0.20},
            ],
            "rubric_hints": ["Emit JSON logs with request_id, latency, and status", "Gate PRs on linting, unit/integration tests, and build", "Redact PII/tokens from logs"],
            "model_answer_outline": (
                "Replace print statements with structured JSON logging containing timestamp, severity, service, latency_ms, and a propagated `request_id`, "
                "while redacting secrets/PII. In GitHub Actions CI, run linting, type checks, automated tests, and container/frontend builds on every PR."
            ),
        },
        {
            "question_id": "obs_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Users report intermittent 2-second latency spikes across an API gateway, Python service, and Postgres DB. "
                "How do Prometheus histograms and OpenTelemetry distributed traces pinpoint the root cause?"
            ),
            "expected_concepts": [
                {"label": "Metrics vs Traces distinction", "terms": ["prometheus", "histogram", "p95", "p99", "trace", "span"], "weight": 0.40},
                {"label": "Context propagation across hops", "terms": ["traceparent", "context", "propagation", "waterfall", "db"], "weight": 0.35},
                {"label": "Cardinality caution", "terms": ["cardinality", "label", "exemplar", "sampling"], "weight": 0.25},
            ],
            "rubric_hints": ["Prometheus histograms quantify p95/p99 without masking tail spikes like averages", "OTel traces show per-span time across gateway -> app -> DB", "Avoid high-cardinality Prometheus labels like user_id"],
            "model_answer_outline": (
                "Prometheus histograms expose true p95/p99 tail latency (unlike averages), while avoiding unbounded labels like user_id. "
                "OpenTelemetry propagates trace context across HTTP and DB drivers so you can inspect a slow trace waterfall—linking metric exemplars "
                "directly to the exact span (GC pause, lock wait, or external call) causing the 2s spike."
            ),
        },
        {
            "question_id": "obs_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Design an SLO-based alerting and progressive canary deployment strategy that catches silent regressions without paging engineers on noise."
            ),
            "expected_concepts": [
                {"label": "SLI/SLO & error budget burn rate", "terms": ["slo", "sli", "error budget", "burn rate", "multi-window"], "weight": 0.40},
                {"label": "Canary analysis & auto-rollback", "terms": ["canary", "rollback", "baseline", "traffic", "automated"], "weight": 0.35},
                {"label": "Actionable vs noisy alerts", "terms": ["symptom", "cause", "runbook", "noise", "alert fatigue"], "weight": 0.25},
            ],
            "rubric_hints": ["Alert on user-facing symptom burn rate rather than raw CPU spikes", "Compare canary slice error/latency SLIs against baseline", "Auto-rollback on SLO gate violation"],
            "model_answer_outline": (
                "Define availability and latency SLIs/SLOs and page only on multi-window error-budget burn-rate alerts (user-impacting symptoms) rather than "
                "transient CPU alerts. Roll out releases to a 5% canary slice, automatically comparing canary SLIs against baseline and rolling back "
                "if error rate or p95 latency breaches thresholds."
            ),
        },
    ],
    "react_typescript": [
        {
            "question_id": "rt_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "In React + TypeScript, why is mutating state arrays directly (`items.push(x)`) a bug, and how would you type "
                "a component's props and async fetch state cleanly using discriminated unions?"
            ),
            "expected_concepts": [
                {"label": "Immutable state & re-render identity", "terms": ["immutable", "reference", "re-render", "spread", "setstate"], "weight": 0.35},
                {"label": "Discriminated union state", "terms": ["discriminated union", "status", "loading", "error", "success", "narrowing"], "weight": 0.40},
                {"label": "Typed props & children", "terms": ["interface", "type", "props", "generic"], "weight": 0.25},
            ],
            "rubric_hints": ["React compares object references (Object.is) to trigger re-renders", "Model { status: 'loading' } | { status: 'error'; error: string } | { status: 'success'; data: T }", "Show immutable update [...items, x]"],
            "model_answer_outline": (
                "React checks state by reference (`Object.is`), so mutating an array in place won't trigger a re-render; create a new array (`[...prev, item]`). "
                "Use a TypeScript discriminated union (`{ status: 'loading' } | { status: 'error'; message: string } | { status: 'success'; data: T }`) "
                "so invalid state combinations become unrepresentable and TypeScript narrows `data` automatically."
            ),
        },
        {
            "question_id": "rt_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A search input triggers a `useEffect` fetch on every keystroke, and users sometimes see stale results from an older, slower request. "
                "How do you fix this race condition and avoid unnecessary renders?"
            ),
            "expected_concepts": [
                {"label": "AbortController / cleanup cancellation", "terms": ["abortcontroller", "signal", "cleanup", "race", "ignore", "cancel"], "weight": 0.45},
                {"label": "Debouncing / query library", "terms": ["debounce", "tanstack", "react query", "swr", "timeout"], "weight": 0.30},
                {"label": "Stale closure / dependency array", "terms": ["dependency", "stale", "effect"], "weight": 0.25},
            ],
            "rubric_hints": ["Pass AbortController.signal into fetch/axios and abort in effect cleanup", "Debounce input before triggering requests", "Or delegate caching/dedup to TanStack Query"],
            "model_answer_outline": (
                "Create an `AbortController` inside `useEffect`, pass `signal` to fetch/Axios, and call `controller.abort()` in the cleanup function "
                "(or track an `ignore` boolean) so out-of-order responses never overwrite newer state. Pair with input debouncing or TanStack Query."
            ),
        },
        {
            "question_id": "rt_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "A dashboard with 5,000 live rows and multiple charts lags on every filter change. How do you profile and optimize "
                "React rendering without sprinkling `useMemo` blindly?"
            ),
            "expected_concepts": [
                {"label": "React Profiler & state colocation", "terms": ["profiler", "colocate", "split", "context", "re-render", "flamegraph"], "weight": 0.35},
                {"label": "Virtualization / deferred transitions", "terms": ["virtualiz", "windowing", "usetransition", "usedeferredvalue", "pagination"], "weight": 0.40},
                {"label": "Targeted memoization", "terms": ["usememo", "memo", "reference", "derived"], "weight": 0.25},
            ],
            "rubric_hints": ["Profile with React DevTools Profiler first", "Colocate fast-changing state and virtualize 5,000 DOM rows", "Use useTransition / useDeferredValue for non-urgent chart updates"],
            "model_answer_outline": (
                "Measure with React DevTools Profiler to find what actually re-renders. Colocate state or split contexts so filter inputs don't "
                "re-render unrelated subtrees, virtualize the 5,000-row table (TanStack Virtual) to bound DOM nodes, wrap heavy chart recalculations "
                "in `useTransition` / `useDeferredValue`, and memoize only verified bottlenecks."
            ),
        },
    ],
    "frontend_ui_accessibility": [
        {
            "question_id": "a11y_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A developer built a clickable card using `<div onClick={...}>` and removed `:focus` outlines in CSS. "
                "Why does this fail WCAG accessibility, and how do you fix it cleanly in Tailwind?"
            ),
            "expected_concepts": [
                {"label": "Semantic button/link element", "terms": ["button", "semantic", "keyboard", "enter", "space", "tabindex"], "weight": 0.40},
                {"label": "Visible focus-visible ring", "terms": ["focus-visible", "outline", "ring", "focus", "wcag"], "weight": 0.35},
                {"label": "Contrast & screen-reader label", "terms": ["contrast", "aria", "screen reader", "label"], "weight": 0.25},
            ],
            "rubric_hints": ["Use native <button> or <a> for keyboard Enter/Space & focusability", "Replace outline-none with Tailwind focus-visible:ring-2", "Verify 4.5:1 text contrast"],
            "model_answer_outline": (
                "A `<div>` is neither focusable via Tab nor activatable via Enter/Space and lacks an interactive role for screen readers. "
                "Use a native `<button>` or `<a>`, and never strip focus indicators—use Tailwind's `focus-visible:outline-none focus-visible:ring-2` "
                "so keyboard users see clear focus while maintaining >=4.5:1 color contrast."
            ),
        },
        {
            "question_id": "a11y_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Walk through the ARIA attributes, focus management, and keyboard interactions required to build an accessible modal dialog."
            ),
            "expected_concepts": [
                {"label": "Dialog ARIA roles & labels", "terms": ["role=\"dialog\"", "aria-modal", "aria-labelledby", "dialog", "inert"], "weight": 0.35},
                {"label": "Focus trap & return focus", "terms": ["focus trap", "restore", "return focus", "initial focus", "tab"], "weight": 0.40},
                {"label": "Escape dismissal & scroll lock", "terms": ["escape", "esc", "backdrop", "keyboard"], "weight": 0.25},
            ],
            "rubric_hints": ["Use native <dialog> or role='dialog' + aria-modal='true' + aria-labelledby", "Move focus inside on open, trap Tab, and restore focus to trigger on close", "Support Escape key dismissal"],
            "model_answer_outline": (
                "Use native `<dialog>` or `role='dialog'` with `aria-modal='true'` and `aria-labelledby`. On open, move focus into the dialog "
                "and trap Tab/Shift+Tab (or mark background `inert`), dismiss on `Escape`, and restore focus to the triggering element on close."
            ),
        },
        {
            "question_id": "a11y_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "How do you architect a responsive multi-theme (dark/light + high-contrast) design system in Tailwind CSS with "
                "fluid layout tokens, reduced-motion support, and automated accessibility CI checks?"
            ),
            "expected_concepts": [
                {"label": "Semantic CSS design tokens", "terms": ["css variables", "tokens", "semantic", "theme", "contrast", "prefers-color-scheme"], "weight": 0.35},
                {"label": "Reduced motion & responsive grid", "terms": ["prefers-reduced-motion", "motion-reduce", "grid", "clamp", "container"], "weight": 0.35},
                {"label": "Automated axe / Playwright checks", "terms": ["axe", "playwright", "lighthouse", "ci", "keyboard"], "weight": 0.30},
            ],
            "rubric_hints": ["Bind Tailwind utilities to semantic CSS custom properties", "Honor prefers-reduced-motion and fluid spacing/typography", "Run axe-core checks in Playwright CI + manual keyboard audit"],
            "model_answer_outline": (
                "Map semantic CSS variables (`--surface`, `--text-primary`, `--accent`) into Tailwind theme tokens so dark, light, and high-contrast "
                "modes swap cleanly while guaranteeing WCAG contrast ratios. Honor `prefers-reduced-motion` (`motion-reduce:`), use CSS Grid/container "
                "queries for fluid cards, and gate PRs with `axe-core` in Playwright plus manual screen-reader/keyboard testing."
            ),
        },
    ],
    "data_visualization": [
        {
            "question_id": "viz_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "An executive asks for a 3D pie chart with 14 product categories and dual truncated y-axes on a companion revenue bar chart. "
                "Why are these problematic, and what charts would you recommend instead?"
            ),
            "expected_concepts": [
                {"label": "Pie angle/3D distortion critique", "terms": ["pie", "3d", "angle", "horizontal bar", "sorted", "compare"], "weight": 0.40},
                {"label": "Zero-baseline bar rule", "terms": ["zero", "baseline", "truncate", "bar", "exaggerate", "dual axis"], "weight": 0.35},
                {"label": "Clutter reduction & direct labels", "terms": ["label", "color", "other", "small multiples"], "weight": 0.25},
            ],
            "rubric_hints": ["Replace 14-slice 3D pie with sorted horizontal bar chart", "Keep bar chart y-axis starting at zero", "Avoid confusing dual axes; use small multiples or stacked/indexed views"],
            "model_answer_outline": (
                "Humans judge lengths far more accurately than 3D pie angles, especially across 14 slices—use a sorted horizontal bar chart "
                "(grouping long-tail items into 'Other'). Bar charts must start at a zero baseline so lengths remain proportional, and separate "
                "small-multiple charts beat misleading dual y-axes."
            ),
        },
        {
            "question_id": "viz_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "How would you design an executive SaaS retention & funnel dashboard that surfaces actionable anomalies without overwhelming "
                "stakeholders with vanity metrics?"
            ),
            "expected_concepts": [
                {"label": "Cohort & funnel visual design", "terms": ["cohort", "heatmap", "funnel", "dropoff", "retention"], "weight": 0.40},
                {"label": "Actionable context & baselines", "terms": ["target", "benchmark", "period-over-period", "annotation", "segment"], "weight": 0.35},
                {"label": "Hierarchy & drill-down", "terms": ["kpi", "hierarchy", "filter", "drill", "colorblind"], "weight": 0.25},
            ],
            "rubric_hints": ["Use cohort retention heatmap + step-by-step conversion funnel", "Pair KPIs with targets/prior-period deltas and annotations", "Organize top-down from summary KPIs to segment drill-downs"],
            "model_answer_outline": (
                "Lead with 3–4 decision-grade KPIs showing vs-target and period-over-period deltas, followed by a conversion funnel highlighting "
                "the largest drop-off step and a monthly cohort retention heatmap. Add event annotations for product launches, allow segment filtering, "
                "and use colorblind-safe sequential palettes."
            ),
        },
        {
            "question_id": "viz_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Monthly revenue dropped 8% while signups rose 12%. Explain how Simpson's Paradox could hide behind aggregate charts "
                "and how you structure interactive BI slicing to prevent misdiagnosis."
            ),
            "expected_concepts": [
                {"label": "Simpson's Paradox / mix shift", "terms": ["simpson", "mix shift", "segment", "aggregate", "weighted", "confounder"], "weight": 0.45},
                {"label": "Decomposition / bridge chart", "terms": ["waterfall", "decomposition", "arpu", "mix", "channel", "tier"], "weight": 0.30},
                {"label": "Metric governance / semantic layer", "terms": ["semantic layer", "definition", "dbt", "trust"], "weight": 0.25},
            ],
            "rubric_hints": ["Explain how channel/tier mix shift reverses aggregate trends", "Add segment breakdown / waterfall decomposition", "Standardize KPI definitions in a semantic layer"],
            "model_answer_outline": (
                "Aggregate metrics can drop even when every segment improves (or vice versa) if low-ARPU self-serve signups surge and shift the "
                "customer mix (Simpson's Paradox). Decompose KPIs using a revenue bridge/waterfall across acquisition channel, plan tier, and geo, "
                "and enforce consistent metric definitions in a governed semantic layer."
            ),
        },
    ],
    "testing_git_workflow": [
        {
            "question_id": "tst_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Compare unit tests vs integration tests for a service that computes skill gaps and saves user profiles, "
                "and explain when to mock vs use a real test database."
            ),
            "expected_concepts": [
                {"label": "Unit vs integration boundaries", "terms": ["unit", "integration", "pure", "boundary", "contract", "end-to-end"], "weight": 0.40},
                {"label": "Mocking tradeoffs", "terms": ["mock", "stub", "external", "database", "real", "sqlite", "postgres"], "weight": 0.35},
                {"label": "Deterministic fast feedback", "terms": ["deterministic", "flaky", "fast", "fixture"], "weight": 0.25},
            ],
            "rubric_hints": ["Unit test pure scoring math without mocks", "Integration test DB/API boundaries with ephemeral DB or test client", "Mock external network APIs so tests stay deterministic"],
            "model_answer_outline": (
                "Unit tests verify pure scoring and business logic quickly with zero I/O; integration tests verify FastAPI routes, serialization, "
                "and SQL queries against an ephemeral test DB (or TestClient). Mock only external third-party HTTP/LLM APIs rather than mocking your "
                "own SQL queries, keeping tests fast and deterministic."
            ),
        },
        {
            "question_id": "tst_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Your feature branch has 15 messy WIP commits and is 20 commits behind `main`. Compare `git merge` vs `git rebase` "
                "(and squash), and explain when force-pushing is dangerous."
            ),
            "expected_concepts": [
                {"label": "Rebase linear history vs merge", "terms": ["rebase", "merge", "linear", "history", "squash", "commit"], "weight": 0.40},
                {"label": "Shared branch force-push rule", "terms": ["force-with-lease", "force", "shared", "main", "rewrite"], "weight": 0.35},
                {"label": "Bisect & conflict resolution", "terms": ["bisect", "conflict", "clean"], "weight": 0.25},
            ],
            "rubric_hints": ["Rebase replays commits linearly onto main; interactive squash cleans WIP commits", "Never rewrite history on shared branches; use --force-with-lease on solo PR branches", "Clean commits make git bisect effective"],
            "model_answer_outline": (
                "Use `git rebase -i main` to squash WIP commits into logical units on a clean linear history (making `git bisect` easy), whereas `merge` "
                "preserves branch topology with a merge commit. Never rebase/force-push shared branches like `main`; on your own PR branch, always prefer "
                "`--force-with-lease` over `--force` so you don't overwrite a teammate's push."
            ),
        },
        {
            "question_id": "tst_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Your team has 85% line coverage yet production bugs still slip through on state transitions and async race conditions. "
                "How do you upgrade your testing strategy?"
            ),
            "expected_concepts": [
                {"label": "Behavior/invariant & property testing", "terms": ["property", "hypothesis", "invariant", "edge case", "mutation", "branch"], "weight": 0.40},
                {"label": "Contract & concurrency testing", "terms": ["contract", "concurrency", "race", "playwright", "e2e", "snapshot"], "weight": 0.35},
                {"label": "Coverage metric fallacy", "terms": ["line coverage", "assertion", "meaningful"], "weight": 0.25},
            ],
            "rubric_hints": ["Line coverage doesn't verify assertions or state invariants", "Add property-based testing (Hypothesis) and contract tests", "Test concurrency/ordering and critical E2E user journeys"],
            "model_answer_outline": (
                "High line coverage only proves lines executed, not that invariants held. Add property-based testing (e.g., Hypothesis) for scoring "
                "invariants and monotonic bounds, mutation testing or branch coverage on critical paths, API contract tests, concurrency stress tests, "
                "and deterministic Playwright E2E checks for critical user flows."
            ),
        },
    ],
    "embedded_c_firmware": [
        {
            "question_id": "emb_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A battery-powered STM32 sensor node must sample an ADC every 10 ms while sleeping between readings. "
                "How do you use interrupts, DMA, and an RTOS task to meet the deadline without blocking the CPU?"
            ),
            "expected_concepts": [
                {"label": "Interrupt + DMA sampling", "terms": ["interrupt", "dma", "adc", "buffer", "non-blocking"], "weight": 0.40},
                {"label": "RTOS scheduling", "terms": ["rtos", "task", "priority", "tick", "deadline", "queue"], "weight": 0.35},
                {"label": "Low-power sleep", "terms": ["sleep", "tickless", "wfi", "power", "idle"], "weight": 0.25},
            ],
            "rubric_hints": ["Use ADC+DMA so sampling does not spin the CPU", "Hand buffers to an RTOS task via queue/stream buffer", "Enter tickless low-power sleep between deadlines"],
            "model_answer_outline": (
                "Configure the ADC in continuous conversion mode with DMA into a double buffer so samples arrive without CPU polling. "
                "Signal an RTOS task through a queue or stream buffer, process each frame at the required priority, and use tickless idle/WFI "
                "so the MCU sleeps between deadlines while the timer wakes it for the next sample window."
            ),
        },
        {
            "question_id": "emb_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Firmware intermittently corrupts a shared ring buffer between an ISR and a FreeRTOS task. "
                "What concurrency rules and RTOS primitives prevent the race?"
            ),
            "expected_concepts": [
                {"label": "Critical sections & atomic access", "terms": ["critical section", "atomic", "volatile", "disable interrupt", "mutex"], "weight": 0.40},
                {"label": "Producer/consumer primitives", "terms": ["queue", "stream buffer", "semaphore", "producer", "consumer"], "weight": 0.35},
                {"label": "Priority inversion control", "terms": ["priority inversion", "priority ceiling", "inheritance", "isr-safe"], "weight": 0.25},
            ],
            "rubric_hints": ["Keep ISR work minimal and defer processing to a task", "Protect shared indices or use an ISR-safe queue", "Account for priority inversion when a task takes a mutex"],
            "model_answer_outline": (
                "Prefer an ISR-safe queue or stream buffer over a hand-rolled shared buffer, keeping the ISR short. If shared state is unavoidable, "
                "guard index updates with a minimal critical section or atomics, mark hardware-visible state volatile, and use a mutex with priority "
                "inheritance/ceiling when a task-level critical section can block higher-priority work."
            ),
        },
        {
            "question_id": "emb_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "A deployed device fleet shows rare watchdog resets under heavy I2C traffic. "
                "How do you diagnose the root cause and harden the firmware for production?"
            ),
            "expected_concepts": [
                {"label": "Watchdog & deadline analysis", "terms": ["watchdog", "timeout", "reset", "latency", "deadline", "starvation"], "weight": 0.35},
                {"label": "Bus recovery & error handling", "terms": ["i2c", "nack", "bus recovery", "retry", "timeout", "error"], "weight": 0.35},
                {"label": "Crash telemetry", "terms": ["trace", "log", "telemetry", "crash dump", "stack", "persist"], "weight": 0.30},
            ],
            "rubric_hints": ["Persist reset reason, task traces, and bus error counters", "Add bounded I2C timeouts plus clock-stretching/bus-recovery handling", "Kick the watchdog only from a proven-healthy scheduling point"],
            "model_answer_outline": (
                "Instrument reset cause, high-water marks, task runtimes, and I2C error counters into persistent telemetry, then reproduce the load. "
                "Bound every bus transaction with timeouts and retries, implement bus recovery for stuck SDA/SCL, and only refresh the watchdog from a "
                "supervisor task that verifies all critical deadlines are healthy rather than from the bus ISR."
            ),
        },
    ],
    "vlsi_hardware_design": [
        {
            "question_id": "vlsi_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Write the rules for a synthesizable Verilog state machine: blocking vs non-blocking assignments, reset strategy, and avoiding inferred latches."
            ),
            "expected_concepts": [
                {"label": "Non-blocking sequential logic", "terms": ["non-blocking", "always_ff", "sequential", "clock", "flip-flop"], "weight": 0.35},
                {"label": "Complete combinational branches", "terms": ["default", "else", "latch", "combinational", "always_comb"], "weight": 0.35},
                {"label": "Reset & state encoding", "terms": ["reset", "synchronous", "asynchronous", "state encoding", "one-hot"], "weight": 0.30},
            ],
            "rubric_hints": ["Use non-blocking assignments in clocked blocks", "Assign every combinational path/default to avoid latches", "Choose an explicit reset and state encoding strategy"],
            "model_answer_outline": (
                "Use non-blocking assignments in an always_ff block for state and registered outputs, and fully specify every branch/default in always_comb "
                "so no latch is inferred. Pick synchronous or asynchronous reset deliberately, encode states explicitly (e.g., one-hot or binary), and keep "
                "combinational next-state logic separate from registered state updates."
            ),
        },
        {
            "question_id": "vlsi_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A block passes timing at the slow corner but fails setup at the fast corner because data crosses a clock domain. "
                "How do you safely handle the clock-domain crossing and constrain it?"
            ),
            "expected_concepts": [
                {"label": "Synchronizers & metastability", "terms": ["synchronizer", "metastability", "two-flop", "async", "clock domain"], "weight": 0.35},
                {"label": "CDC structures", "terms": ["fifo", "handshake", "gray code", "toggle", "async fifo"], "weight": 0.35},
                {"label": "Constraints & STA", "terms": ["set_false_path", "set_max_delay", "constraint", "timing", "sdc"], "weight": 0.30},
            ],
            "rubric_hints": ["Synchronize single-bit signals with a two-flop synchronizer", "Use async FIFO or handshake for multi-bit buses", "Constrain CDC paths explicitly in SDC"],
            "model_answer_outline": (
                "Never sample multi-bit data directly across domains. Use a two-flop synchronizer for stable single-bit control, gray-coded counters or an "
                "async FIFO for buses, and a request/acknowledge handshake when throughput allows. Declare the crossing in SDC with false-path/max-delay "
                "constraints and verify with a CDC checker."
            ),
        },
        {
            "question_id": "vlsi_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Post-synthesis static timing analysis reports setup violations on a 500 MHz path with ten levels of logic. "
                "How do you close timing without breaking functionality?"
            ),
            "expected_concepts": [
                {"label": "Critical-path restructuring", "terms": ["critical path", "pipeline", "retiming", "logic levels", "register"], "weight": 0.35},
                {"label": "Physical & synthesis optimization", "terms": ["floorplan", "placement", "synthesis", "buffer", "clock skew"], "weight": 0.35},
                {"label": "PPA tradeoffs", "terms": ["power", "area", "latency", "tradeoff", "utilization"], "weight": 0.30},
            ],
            "rubric_hints": ["Pipeline or retime the longest logic cone", "Reduce fanout and improve placement/clock skew", "Re-check power/area and functional equivalence after changes"],
            "model_answer_outline": (
                "Identify the exact failing path and split the logic cone with a pipeline register or retiming, reducing levels between flops. "
                "Then improve physical implementation via placement/floorplan, buffering, and clock-skew control, and re-run equivalence plus power/area "
                "checks to confirm the PPA tradeoff is acceptable."
            ),
        },
    ],
    "iot_robotics": [
        {
            "question_id": "iot_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A mobile robot's wheel odometry drifts badly on slippery floors. "
                "How do you combine wheel encoders with an IMU to produce a more reliable pose estimate?"
            ),
            "expected_concepts": [
                {"label": "Sensor fusion", "terms": ["sensor fusion", "kalman", "complementary", "odometry", "imu"], "weight": 0.40},
                {"label": "Noise & calibration", "terms": ["noise", "bias", "calibration", "covariance", "drift"], "weight": 0.35},
                {"label": "Closed-loop validation", "terms": ["ground truth", "mocap", "lidar", "test", "error"], "weight": 0.25},
            ],
            "rubric_hints": ["Fuse encoder velocity with IMU angular rate", "Model bias/noise and calibrate sensors", "Validate against an independent ground-truth source"],
            "model_answer_outline": (
                "Fuse wheel-encoder velocity with IMU angular rate/yaw in an EKF or complementary filter, modeling wheel slip and gyro bias explicitly. "
                "Calibrate noise covariances, add a lidar or fiducial correction when available, and validate drift against a measured ground-truth trajectory "
                "on the same floor surface."
            ),
        },
        {
            "question_id": "iot_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Device telemetry over MQTT QoS 1 arrives duplicated and occasionally out of order during network flaps. "
                "How do you make the cloud ingestion pipeline correct and resilient?"
            ),
            "expected_concepts": [
                {"label": "Idempotent ingestion", "terms": ["idempotent", "deduplicate", "message id", "upsert", "qos"], "weight": 0.40},
                {"label": "Ordering & timestamps", "terms": ["timestamp", "sequence", "ordering", "watermark", "late"], "weight": 0.30},
                {"label": "Backpressure & buffering", "terms": ["buffer", "backpressure", "queue", "retain", "offline"], "weight": 0.30},
            ],
            "rubric_hints": ["Deduplicate on device ID + sequence/message ID", "Use device timestamps and watermarks for late data", "Buffer locally and apply backpressure on reconnect"],
            "model_answer_outline": (
                "Attach a device-generated sequence and timestamp to every message and deduplicate/upsert on (device_id, sequence) in the sink. "
                "Treat ordering with event time plus watermarks, buffer on the device during outages, and use QoS 1 with bounded in-flight windows and "
                "backpressure so reconnects do not overwhelm ingestion."
            ),
        },
        {
            "question_id": "iot_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "An OTA firmware update bricks 8% of a 5,000-device fleet. "
                "How should the rollout, rollback, and device recovery strategy be redesigned?"
            ),
            "expected_concepts": [
                {"label": "Staged canary rollout", "terms": ["canary", "staged", "cohort", "percentage", "rollout"], "weight": 0.35},
                {"label": "A/B partitions & rollback", "terms": ["a/b", "dual bank", "rollback", "bootloader", "signed", "verify"], "weight": 0.35},
                {"label": "Health gating & recovery", "terms": ["watchdog", "heartbeat", "health", "recovery", "telemetry", "revert"], "weight": 0.30},
            ],
            "rubric_hints": ["Roll out to a small canary cohort before the fleet", "Use signed A/B partitions with automatic revert on failed boot", "Gate promotion on heartbeat and error-rate telemetry"],
            "model_answer_outline": (
                "Ship updates to a small canary cohort and gate promotion on heartbeat, error-rate, and watchdog telemetry. Use signed dual-bank A/B "
                "partitions so a failed boot automatically reverts to the last known-good image, keep a recovery bootloader, and stagger the rollout "
                "with per-cohort pause/abort controls."
            ),
        },
    ],
    "cad_bim_modeling": [
        {
            "question_id": "bim_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A Revit model contains duplicate walls, unhosted elements, and recurring MEP clashes. "
                "What coordination workflow and model hygiene rules do you establish?"
            ),
            "expected_concepts": [
                {"label": "Federated coordination", "terms": ["federated", "link", "navisworks", "clash detection", "coordination"], "weight": 0.40},
                {"label": "Model hygiene", "terms": ["duplicate", "purge", "warnings", "worksets", "families"], "weight": 0.35},
                {"label": "Clash matrix & sign-off", "terms": ["clash matrix", "priority", "sign-off", "bcf", "issue"], "weight": 0.25},
            ],
            "rubric_hints": ["Link discipline models and run a prioritized clash matrix", "Purge duplicates and resolve Revit warnings before coordination", "Track issues to sign-off with BCF/issue logs"],
            "model_answer_outline": (
                "Establish a federated model with discipline links, run a prioritized clash matrix (hard vs soft, structure vs MEP), and assign owners. "
                "Clean each model first by purging duplicates, fixing unhosted elements and warnings, and standardizing families/worksets. Track issues "
                "through BCF or an issue log until sign-off."
            ),
        },
        {
            "question_id": "bim_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "You need reliable quantity takeoff from BIM into a cost estimate every week. "
                "How do you structure parameters, schedules, and validation so the numbers are trustworthy?"
            ),
            "expected_concepts": [
                {"label": "Parameter & classification standards", "terms": ["parameter", "shared parameter", "classification", "ifc", "uniclass"], "weight": 0.35},
                {"label": "Schedules & extraction", "terms": ["schedule", "takeoff", "quantity", "filter", "export"], "weight": 0.35},
                {"label": "Validation & reconciliation", "terms": ["validation", "reconcile", "audit", "variance", "version"], "weight": 0.30},
            ],
            "rubric_hints": ["Use shared parameters and a classification standard", "Drive takeoff from filtered schedules, not manual counts", "Reconcile deltas against cost/estimating baselines"],
            "model_answer_outline": (
                "Standardize model data with shared parameters and a classification system (e.g., Uniclass/IFC), then generate takeoff from filtered "
                "schedules rather than manual counts. Version the model, validate completeness against design quantities, and reconcile week-over-week "
                "variance with the estimator before publishing the cost estimate."
            ),
        },
        {
            "question_id": "bim_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "A multi-discipline project needs ISO 19650-aligned information management across design, construction, and handover. "
                "How do you govern the common data environment, naming, and model progression?"
            ),
            "expected_concepts": [
                {"label": "CDE states & governance", "terms": ["common data environment", "cde", "wip", "shared", "published", "archive"], "weight": 0.35},
                {"label": "Naming & metadata standards", "terms": ["iso 19650", "naming", "metadata", "suitability", "revision"], "weight": 0.35},
                {"label": "LOD/LOI & handover", "terms": ["lod", "loi", "information requirement", "eir", "handover", "asset"], "weight": 0.30},
            ],
            "rubric_hints": ["Define CDE WIP/shared/published/archive transitions", "Enforce naming, suitability, and revision metadata", "Tie model progression to exchange information requirements and handover"],
            "model_answer_outline": (
                "Define the CDE with explicit WIP, shared, published, and archive states plus approval gates. Enforce the project naming convention, "
                "suitability codes, revision metadata, and ISO 19650 information requirements, and tie LOD/LOI progression to each exchange so the "
                "handover asset model matches the employer's information requirements."
            ),
        },
    ],
    "engineering_simulation": [
        {
            "question_id": "sim_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "An FEA result differs from physical test data by 30%. "
                "How do you check boundary conditions, mesh quality, and material assumptions before trusting the model?"
            ),
            "expected_concepts": [
                {"label": "Boundary conditions & loads", "terms": ["boundary condition", "load", "constraint", "support", "fixture"], "weight": 0.35},
                {"label": "Mesh convergence", "terms": ["mesh", "convergence", "refinement", "element", "stress concentration"], "weight": 0.35},
                {"label": "Material & validation", "terms": ["material", "yield", "validation", "test data", "calibration"], "weight": 0.30},
            ],
            "rubric_hints": ["Verify supports/loads match the physical setup", "Run a mesh convergence study at the measured location", "Calibrate material properties against test coupons"],
            "model_answer_outline": (
                "First reproduce the physical boundary conditions and load path, then run a mesh convergence study at the measurement location rather than "
                "trusting a single mesh. Check material model/yield assumptions against coupon data, inspect contact and nonlinear settings, and calibrate "
                "the model until predicted strain/stress matches measured response within a stated tolerance."
            ),
        },
        {
            "question_id": "sim_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A Simulink control model oscillates and sometimes diverges when connected to a stiff plant. "
                "How do you choose solver settings and validate the model before deployment?"
            ),
            "expected_concepts": [
                {"label": "Solver & step size", "terms": ["solver", "step size", "stiff", "ode", "fixed step", "variable step"], "weight": 0.35},
                {"label": "Stability & anti-windup", "terms": ["stability", "anti-windup", "saturation", "gain", "damping"], "weight": 0.35},
                {"label": "Validation against data", "terms": ["validation", "test data", "step response", "bode", "hardware"], "weight": 0.30},
            ],
            "rubric_hints": ["Use a stiff/variable-step solver and tighten tolerances", "Check saturation and anti-windup in the controller", "Validate step/bode response against measured plant data"],
            "model_answer_outline": (
                "Start with a stiff variable-step solver and tighten tolerances, or a fixed step small enough for the fastest mode. Inspect controller "
                "saturation/anti-windup and re-tune gains or add damping, then validate step and frequency responses against measured plant data before "
                "generating code for hardware."
            ),
        },
        {
            "question_id": "sim_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "You must build a digital twin for predictive maintenance of rotating equipment. "
                "How do you calibrate it, quantify uncertainty, and keep it trustworthy as the asset degrades?"
            ),
            "expected_concepts": [
                {"label": "Calibration & parameter estimation", "terms": ["calibration", "parameter estimation", "optimization", "identifiability"], "weight": 0.35},
                {"label": "Uncertainty quantification", "terms": ["uncertainty", "monte carlo", "confidence", "sensitivity", "bayesian"], "weight": 0.35},
                {"label": "Drift & model updates", "terms": ["drift", "residual", "retrain", "update", "monitoring", "residual"], "weight": 0.30},
            ],
            "rubric_hints": ["Calibrate identifiable parameters against operating data", "Quantify uncertainty with sensitivity/Monte Carlo or Bayesian methods", "Monitor residuals and re-calibrate as the asset degrades"],
            "model_answer_outline": (
                "Calibrate only identifiable parameters against representative operating data, then propagate uncertainty with sensitivity analysis, "
                "Monte Carlo, or Bayesian updating to produce confidence bounds. Monitor prediction residuals against live sensor data, flag drift, and "
                "schedule re-calibration or model updates as the asset degrades."
            ),
        },
    ],
    "industrial_automation": [
        {
            "question_id": "ind_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A conveyor line jams when two photo-eyes disagree and the motor keeps running. "
                "What PLC interlocks and safe-stop logic do you add?"
            ),
            "expected_concepts": [
                {"label": "Interlock & safe stop", "terms": ["interlock", "safe stop", "estop", "safety", "fault"], "weight": 0.40},
                {"label": "Sensor disagreement handling", "terms": ["sensor", "photo-eye", "debounce", "redundant", "disagreement"], "weight": 0.35},
                {"label": "Alarm & recovery", "terms": ["alarm", "hmi", "reset", "recovery", "diagnostic"], "weight": 0.25},
            ],
            "rubric_hints": ["Stop the motor on contradictory sensor states", "Debounce/validate sensors and use redundant coverage", "Surface a clear alarm and require a deliberate reset"],
            "model_answer_outline": (
                "Add a PLC interlock that immediately commands a safe stop when the photo-eyes disagree or a jam timer expires, using debounced/redundant "
                "sensor logic. Wire the stop through the safety path (not only standard logic), raise a specific HMI alarm with the failing sensor, and "
                "require an operator reset plus a clear-jam confirmation before restart."
            ),
        },
        {
            "question_id": "ind_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "A PID flow-control loop oscillates around setpoint after a valve replacement. "
                "How do you tune it and protect against windup and dead time?"
            ),
            "expected_concepts": [
                {"label": "PID tuning method", "terms": ["pid", "gain", "integral", "derivative", "tune", "ziegler"], "weight": 0.35},
                {"label": "Windup & saturation", "terms": ["anti-windup", "saturation", "clamp", "integral windup", "limit"], "weight": 0.35},
                {"label": "Dead time & filtering", "terms": ["dead time", "delay", "filter", "derivative", "sample"], "weight": 0.30},
            ],
            "rubric_hints": ["Re-identify the process dead time before tuning", "Add anti-windup and output clamps", "Filter derivative or use PI if noise dominates"],
            "model_answer_outline": (
                "Re-identify the loop with a step test to capture the new gain and dead time, then tune P/I (and D only if measurement noise allows), "
                "applying anti-windup and output clamps. Filter the process variable, use derivative-on-measurement, and verify stability with a setpoint "
                "step before returning to automatic control."
            ),
        },
        {
            "question_id": "ind_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "A SCADA/OT network is being connected to enterprise IT for analytics. "
                "How do you segment it and secure OPC UA/Modbus access without disrupting production?"
            ),
            "expected_concepts": [
                {"label": "Purdue/zone segmentation", "terms": ["purdue", "dmz", "segmentation", "zone", "firewall", "conduit"], "weight": 0.35},
                {"label": "Protocol security", "terms": ["opc ua", "certificate", "sign", "encrypt", "modbus", "least privilege"], "weight": 0.35},
                {"label": "Change control & monitoring", "terms": ["change control", "monitoring", "ids", "audit", "rollback", "pilot"], "weight": 0.30},
            ],
            "rubric_hints": ["Place a DMZ between OT and IT with allow-listed conduits", "Use OPC UA certificates/signing; treat Modbus as untrusted", "Pilot changes with rollback and monitor OT traffic"],
            "model_answer_outline": (
                "Follow Purdue/zone-and-conduit segmentation with a DMZ and allow-listed one-way or brokered flows between OT and IT. Expose data through "
                "an OPC UA server with certificates, signing and least-privilege roles, treating Modbus as untrusted and read-only where possible. Pilot "
                "changes under change control with rollback, and monitor OT traffic with IDS/audit logs."
            ),
        },
    ],
    "qa_test_automation": [
        {
            "question_id": "qa_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Manual regression takes three days before every release. "
                "Which tests do you automate first, and how do you structure the suite?"
            ),
            "expected_concepts": [
                {"label": "Risk-based prioritization", "terms": ["risk", "priority", "critical", "business impact", "smoke"], "weight": 0.40},
                {"label": "Test pyramid & layering", "terms": ["test pyramid", "unit", "integration", "e2e", "layer"], "weight": 0.35},
                {"label": "Stable automation design", "terms": ["page object", "fixture", "deterministic", "data setup", "selector"], "weight": 0.25},
            ],
            "rubric_hints": ["Start with high-risk smoke and revenue-critical paths", "Balance unit/integration/E2E per the test pyramid", "Use stable selectors, fixtures, and deterministic data"],
            "model_answer_outline": (
                "Prioritize high-risk, high-frequency smoke and revenue-critical journeys for E2E automation, and push logic coverage down to unit and "
                "integration tests per the test pyramid. Structure suites with page objects/helpers, deterministic fixtures, stable test IDs, and isolated "
                "data so failures are actionable and parallel-safe."
            ),
        },
        {
            "question_id": "qa_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Your Playwright suite is flaky: about 12% of runs fail on timing and shared test data. "
                "How do you make it deterministic and fast?"
            ),
            "expected_concepts": [
                {"label": "Auto-waiting & robust locators", "terms": ["auto-wait", "locator", "test id", "expect", "timeout"], "weight": 0.35},
                {"label": "Test isolation & data", "terms": ["isolation", "fixture", "seed", "parallel", "independent"], "weight": 0.35},
                {"label": "Flake detection & quarantine", "terms": ["retry", "quarantine", "trace", "report", "flake"], "weight": 0.30},
            ],
            "rubric_hints": ["Replace sleeps with web-first assertions and stable locators", "Give each test isolated, seeded data", "Track flakes with traces and quarantine before fixing"],
            "model_answer_outline": (
                "Remove fixed sleeps in favor of Playwright web-first assertions and role/test-id locators, and isolate every test with its own seeded data "
                "and fixtures so parallel runs cannot collide. Capture traces/videos on failure, track flake rates in CI, quarantine unstable tests, and "
                "fix root causes rather than adding blanket retries."
            ),
        },
        {
            "question_id": "qa_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "You own quality for 20 microservices shipping multiple times a day. "
                "How do you design contract testing, ephemeral environments, and CI quality gates?"
            ),
            "expected_concepts": [
                {"label": "Consumer-driven contracts", "terms": ["contract", "pact", "consumer", "provider", "schema"], "weight": 0.35},
                {"label": "Ephemeral environments & data", "terms": ["ephemeral", "preview", "docker", "seed", "environment"], "weight": 0.35},
                {"label": "CI gates & observability", "terms": ["ci", "gate", "coverage", "canary", "observability", "quarantine"], "weight": 0.30},
            ],
            "rubric_hints": ["Verify consumer-driven contracts in CI for every service", "Spin up ephemeral preview environments with seeded data", "Gate merges on fast checks and monitor post-deploy quality"],
            "model_answer_outline": (
                "Adopt consumer-driven contract tests verified by each provider in CI, so service pairs fail fast without a full E2E grid. Run suites "
                "against ephemeral preview environments with seeded data, gate merges on fast unit/contract checks plus critical smoke, and monitor "
                "post-deploy error/latency signals with canary rollback."
            ),
        },
    ],
    "business_analytics": [
        {
            "question_id": "biz_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "Build a 12-month revenue forecast from sales pipeline and historical conversion data. "
                "What drivers, assumptions, and checks make it defensible?"
            ),
            "expected_concepts": [
                {"label": "Driver-based model", "terms": ["driver", "pipeline", "conversion", "velocity", "assumption"], "weight": 0.40},
                {"label": "Historical validation", "terms": ["historical", "backtest", "variance", "trend", "seasonality"], "weight": 0.35},
                {"label": "Scenario & sensitivity", "terms": ["scenario", "sensitivity", "upside", "downside", "assumption"], "weight": 0.25},
            ],
            "rubric_hints": ["Model pipeline × stage conversion × deal velocity", "Backtest assumptions against historical actuals", "Present base/upside/downside scenarios with sensitivities"],
            "model_answer_outline": (
                "Build a driver-based model from pipeline coverage, stage conversion, deal velocity, and seasonality, documenting every assumption. "
                "Backtest the drivers against prior actuals, reconcile variance, and present base/upside/downside scenarios with sensitivity to the "
                "two or three assumptions that move revenue most."
            ),
        },
        {
            "question_id": "biz_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "Revenue is growing but SaaS unit economics are deteriorating. "
                "Which cohort and efficiency metrics diagnose the problem?"
            ),
            "expected_concepts": [
                {"label": "Cohort retention", "terms": ["cohort", "retention", "churn", "nrr", "expansion"], "weight": 0.35},
                {"label": "Acquisition efficiency", "terms": ["cac", "payback", "ltv", "margin", "efficiency"], "weight": 0.35},
                {"label": "Segment diagnosis", "terms": ["segment", "plan", "channel", "mix", "variance"], "weight": 0.30},
            ],
            "rubric_hints": ["Compare NRR/GRR and churn by acquisition cohort", "Check CAC payback and LTV:CAC by segment", "Isolate mix shifts across plan and channel"],
            "model_answer_outline": (
                "Break growth into new, expansion, and churned revenue by cohort, then compare NRR/GRR and logo churn across cohorts. Layer in CAC "
                "payback and LTV:CAC by segment/channel to find where acquisition or retention economics degraded, and check whether a plan/channel mix "
                "shift is masking the underlying unit-economics problem."
            ),
        },
        {
            "question_id": "biz_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Leadership wants scenario planning for a volatile market. "
                "How do you quantify uncertainty and govern assumptions so the plan stays credible?"
            ),
            "expected_concepts": [
                {"label": "Driver sensitivity", "terms": ["sensitivity", "tornado", "driver", "elasticity", "assumption"], "weight": 0.35},
                {"label": "Probabilistic scenarios", "terms": ["monte carlo", "probability", "distribution", "confidence", "range"], "weight": 0.35},
                {"label": "Governance & refresh", "terms": ["governance", "version", "assumption log", "refresh", "review"], "weight": 0.30},
            ],
            "rubric_hints": ["Rank drivers with sensitivity/tornado analysis", "Use ranges or Monte Carlo instead of single-point forecasts", "Maintain an assumption log with owners and refresh cadence"],
            "model_answer_outline": (
                "Rank drivers with tornado sensitivity, then express uncertain inputs as ranges/distributions and run Monte Carlo or scenario trees to "
                "produce confidence intervals rather than a single point. Keep an assumption log with owners, version the model, and refresh it on a "
                "defined cadence or trigger so leadership sees why the plan changed."
            ),
        },
    ],
    "data_engineering_pipelines": [
        {
            "question_id": "de_found_1",
            "difficulty": "foundational",
            "difficulty_rating": 35.0,
            "prompt": (
                "A nightly CSV export is loaded into the warehouse with a truncate-and-reload script. "
                "How do you make the load incremental, idempotent, and quality-checked?"
            ),
            "expected_concepts": [
                {"label": "Incremental loading", "terms": ["incremental", "watermark", "timestamp", "delta", "merge"], "weight": 0.35},
                {"label": "Idempotency", "terms": ["idempotent", "upsert", "merge", "deduplicate", "rerun"], "weight": 0.35},
                {"label": "Data quality checks", "terms": ["quality", "test", "null", "schema", "freshness", "row count"], "weight": 0.30},
            ],
            "rubric_hints": ["Use a watermark/updated_at for incremental loads", "Merge/upsert on a stable key so reruns are safe", "Add schema, null, uniqueness, and freshness tests"],
            "model_answer_outline": (
                "Replace truncate-and-reload with a watermark-based incremental extract merged/upserted on a stable business key, making reruns "
                "idempotent and deduplicated. Add schema, null, uniqueness, row-count, and freshness tests before publishing, and alert on failures so "
                "bad loads never reach downstream dashboards."
            ),
        },
        {
            "question_id": "de_inter_1",
            "difficulty": "intermediate",
            "difficulty_rating": 60.0,
            "prompt": (
                "An Airflow backfill duplicates rows and overwrites newer partitions. "
                "How do you design the DAG and storage layout for safe reprocessing?"
            ),
            "expected_concepts": [
                {"label": "Partition overwrite semantics", "terms": ["partition", "overwrite", "insert overwrite", "date", "idempotent"], "weight": 0.35},
                {"label": "Idempotent task design", "terms": ["idempotent", "delete insert", "merge", "deduplicate", "task"], "weight": 0.35},
                {"label": "Backfill orchestration", "terms": ["backfill", "catchup", "dag", "run id", "dependency"], "weight": 0.30},
            ],
            "rubric_hints": ["Write each run idempotently into its own date partition", "Use delete+insert or merge scoped to the partition", "Disable catchup or backfill with explicit date ranges and dependencies"],
            "model_answer_outline": (
                "Make each task write idempotently into an explicit date/run partition using insert-overwrite, delete+insert, or merge scoped to that "
                "partition. Disable uncontrolled catchup, trigger backfills with explicit date ranges, and encode dependencies so reruns cannot overwrite "
                "newer partitions or duplicate rows."
            ),
        },
        {
            "question_id": "de_adv_1",
            "difficulty": "advanced",
            "difficulty_rating": 82.0,
            "prompt": (
                "Design a lakehouse ingestion layer for 5 TB/day with schema evolution, lineage, and strict data contracts. "
                "What architecture and safeguards do you choose?"
            ),
            "expected_concepts": [
                {"label": "Table format & partitioning", "terms": ["delta", "iceberg", "hudi", "partition", "compaction", "file size"], "weight": 0.35},
                {"label": "Schema evolution & contracts", "terms": ["schema evolution", "contract", "registry", "compatibility", "validation"], "weight": 0.35},
                {"label": "Lineage & observability", "terms": ["lineage", "catalog", "openlineage", "freshness", "monitoring", "quality"], "weight": 0.30},
            ],
            "rubric_hints": ["Use an open table format with compaction and sane partitioning", "Enforce schema registry/compatibility and contracts at ingestion", "Emit lineage and freshness/quality metrics to a catalog"],
            "model_answer_outline": (
                "Land raw data into an open table format (Iceberg/Delta/Hudi) partitioned by ingestion date plus a high-cardinality key, with compaction "
                "to control file sizes. Enforce a schema registry/contract with backward-compatible evolution and quarantine invalid records, and emit "
                "OpenLineage plus freshness/quality metrics to a catalog for observability."
            ),
        },
    ],
}
