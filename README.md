# LLM-Based Network Management Framework

A modular 4-agent Python framework for privacy-preserving, cost-efficient, and reliability-validated network fault diagnosis using local Large Language Models (**Qwen 2.5** via **Ollama**).

## Architecture

Telemetry flows through four specialized agents in `main.py`:

1. **Privacy Agent (`agents/privacy_agent.py`)**
   - **Input Gate (`process_data`):** Pseudonymizes `device_id` (`Router_01` → `DEVICE_1`), redacts IPv4 addresses and secret patterns (`password`, `token`, `api_key`, `secret`) from logs, and drops `source_ip` and `destination_ip` before saving `sanitized_network_data.csv` (14 columns → 12 columns).
   - **Output Gate (`screen_output`):** Scans LLM-generated `explanation` and `recommended_action` fields to redact any leaked IP addresses or secrets before validation and export.
2. **Efficiency Agent (`agents/efficiency_agent.py`)**
   - Routes each record to avoid unnecessary LLM calls:
     - `RULE_BASED`: Normal telemetry (all 10 metrics within thresholds and `link_status == "UP"`).
     - `CACHE`: Repeated `(device_id, telemetry)` states served from memory.
     - `SMALL_MODEL`: Moderate 1–2 fault records routed to `qwen2.5:0.5b`.
     - `LARGE_LLM`: Severe, multi-fault (`>= 3`), or `LINK_FAILURE` records routed to `qwen2.5:3b`.
3. **LLM Diagnosis Agent (`agents/llm_diagnosis_agent.py`)**
   - Queries local Ollama models (`qwen2.5:0.5b` / `qwen2.5:3b`) in JSON mode (`format="json"`, `temperature=0`, `num_predict=512`) with automatic retries (`retry_limit=2`) and strict Python schema/enum validation.
4. **Reliability Agent (`agents/reliability_agent.py`)**
   - Independently verifies every diagnosis across four deterministic checks:
     - `evidence_valid`: Predicted problems match ground-truth thresholds.
     - `consistency_valid`: Explanation does not contradict `link_status`.
     - `severity_valid`: Severity matches `HIGH` (`LINK_FAILURE` or `>= 3` problems), `MEDIUM` (1–2 problems), or `LOW` (0 problems).
     - `policy_valid`: Blocks unsafe actions (`restart`, `reboot`, `shutdown`, `disable`, `reconfigure`, `delete`, `reset`, `terminate`).
   - Outputs `APPROVED`, `REQUIRES HUMAN APPROVAL` (valid `HIGH`-risk faults), or `REJECTED`.

## Monitored Parameters (10)

| Parameter | Threshold | Problem Label |
|---|---|---|
| `latency_ms` | `> 150` | `HIGH_LATENCY` |
| `packet_loss` | `> 5%` | `HIGH_PACKET_LOSS` |
| `bandwidth_mbps` | `< 200 Mbps` | `LOW_BANDWIDTH` |
| `cpu_usage` | `> 85%` | `HIGH_CPU_USAGE` |
| `memory_usage` | `> 85%` | `HIGH_MEMORY_USAGE` |
| `disk_usage` | `> 90%` | `HIGH_DISK_USAGE` |
| `jitter_ms` | `> 30 ms` | `HIGH_JITTER` |
| `temperature_c` | `> 75 °C` | `HIGH_TEMPERATURE` |
| `error_rate` | `> 2.0%` | `HIGH_ERROR_RATE` |
| `link_status` | `== "DOWN"` | `LINK_FAILURE` |

## Tech Stack

- **Language:** Python 3
- **Data Processing:** `pandas`
- **Local LLM Runtime:** `ollama` (`qwen2.5:0.5b`, `qwen2.5:3b`)

## Project Structure

```text
├── agents/
│   ├── privacy_agent.py
│   ├── efficiency_agent.py
│   ├── llm_diagnosis_agent.py
│   └── reliability_agent.py
├── generate_data.py              # Generates 1,000-row synthetic network_data.csv
├── main.py                       # Runs the full 4-agent pipeline
├── test_ollama.py                # Basic Ollama connectivity test
├── test_llm_agent.py             # Single-row LLM diagnosis test
├── test_llm_retry.py             # Retry mechanism test
├── test_model_selection.py       # Compares qwen2.5:0.5b vs qwen2.5:3b
├── test_reliability_agent.py     # Reliability validation test
├── test_efficiency_cache.py      # Routing & cache test
└── test_diagnosis_cache.py       # End-to-end diagnosis cache test
```

## Setup & Usage

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # Linux/macOS:
   source venv/bin/activate
   ```

2. **Install Python dependencies:**
   ```bash
   pip install pandas ollama
   ```

3. **Pull the local Ollama models:**
   ```bash
   ollama pull qwen2.5:0.5b
   ollama pull qwen2.5:3b
   ```

4. **Generate the dataset and run the pipeline:**
   ```bash
   python generate_data.py
   python main.py
   ```

## Generated Reports

Running `main.py` produces four CSV reports:
- `sanitized_network_data.csv` — Privacy-sanitized input telemetry (12 columns)
- `llm_diagnosis_report.csv` — Screened diagnoses, severity, actions, and explanations
- `reliability_report.csv` — Validation flags, risk levels, and final decisions
- `efficiency_report.csv` — Assigned processing routes alongside final validation decisions
