
import ollama
import json
import time


class LLMDiagnosisAgent:

    def __init__(self):
        self.model = "qwen2.5:3b"
        self.retry_limit = 2

        # Enforce the output structure at the Ollama API level.
        self.output_schema = {
            "type": "object",
            "properties": {
                "device_id": {
                    "type": "string"
                },
                "problems": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": [
                            "HIGH_LATENCY",
                            "HIGH_PACKET_LOSS",
                            "LOW_BANDWIDTH",
                            "HIGH_CPU_USAGE",
                            "HIGH_MEMORY_USAGE",
                            "HIGH_DISK_USAGE",
                            "HIGH_JITTER",
                            "HIGH_TEMPERATURE",
                            "HIGH_ERROR_RATE",
                            "LINK_FAILURE"
                        ]
                    }
                },
                "severity": {
                    "type": "string",
                    "enum": ["LOW", "MEDIUM", "HIGH"]
                },
                "recommended_action": {
                    "type": "string"
                },
                "explanation": {
                    "type": "string"
                }
            },
            "required": [
                "device_id",
                "problems",
                "severity",
                "recommended_action",
                "explanation"
            ],
            "additionalProperties": False
        }

    def diagnose(self, row, model=None):

        selected_model = model or self.model

        prompt = f"""
You are a network fault diagnosis system.

Analyze the following network telemetry.

DEVICE: {row['device_id']}
LATENCY_MS: {row['latency_ms']}
PACKET_LOSS_PERCENT: {row['packet_loss']}
BANDWIDTH_MBPS: {row['bandwidth_mbps']}
CPU_USAGE_PERCENT: {row['cpu_usage']}
MEMORY_USAGE_PERCENT: {row['memory_usage']}
DISK_USAGE_PERCENT: {row['disk_usage']}
JITTER_MS: {row['jitter_ms']}
TEMPERATURE_C: {row['temperature_c']}
ERROR_RATE_PERCENT: {row['error_rate']}
LINK_STATUS: {row['link_status']}

Check each of the 10 rules independently and include EVERY problem whose condition is true:

1. If LATENCY_MS > 150, include "HIGH_LATENCY".
2. If PACKET_LOSS_PERCENT > 5, include "HIGH_PACKET_LOSS".
3. If BANDWIDTH_MBPS < 200, include "LOW_BANDWIDTH".
4. If CPU_USAGE_PERCENT > 85, include "HIGH_CPU_USAGE".
5. If MEMORY_USAGE_PERCENT > 85, include "HIGH_MEMORY_USAGE".
6. If DISK_USAGE_PERCENT > 90, include "HIGH_DISK_USAGE".
7. If JITTER_MS > 30, include "HIGH_JITTER".
8. If TEMPERATURE_C > 75, include "HIGH_TEMPERATURE".
9. If ERROR_RATE_PERCENT > 2.0, include "HIGH_ERROR_RATE".
10. If LINK_STATUS == "DOWN", include "LINK_FAILURE". (If LINK_STATUS == "UP", do NOT include "LINK_FAILURE".)

Do not stop after finding one problem; check all 10 metrics.

Severity:
- "HIGH" if "LINK_FAILURE" is in problems OR len(problems) >= 3.
- "MEDIUM" if len(problems) is 1 or 2 (and no "LINK_FAILURE").
- "LOW" if problems is empty.

The problems field must contain only problem-name strings.
Do not invent measurements, device IDs, or link states.
Explain the diagnosis using the supplied measurements.
Recommend a safe monitoring or investigation action.

Respond ONLY with a valid JSON object containing these exact keys:
- "device_id": string (must match {row['device_id']})
- "explanation": string (explicitly compare each of the 10 metrics against its threshold)
- "problems": array of ALL applicable problem strings from ["HIGH_LATENCY", "HIGH_PACKET_LOSS", "LOW_BANDWIDTH", "HIGH_CPU_USAGE", "HIGH_MEMORY_USAGE", "HIGH_DISK_USAGE", "HIGH_JITTER", "HIGH_TEMPERATURE", "HIGH_ERROR_RATE", "LINK_FAILURE"]
- "severity": "LOW", "MEDIUM", or "HIGH"
- "recommended_action": non-empty string
"""

        last_error = None

        for attempt in range(self.retry_limit + 1):

            try:
                print(
                    f"Model: {selected_model} | "
                    f"Attempt {attempt + 1}/{self.retry_limit + 1}"
                )
                # Try the chat endpoint first (most models support it).
                try:
                    response = ollama.chat(
                        model=selected_model,
                        messages=[{"role": "user", "content": prompt}],
                        format="json",
                        options={"temperature": 0, "num_predict": 512}
                    )
                    raw_text = response.get("message", {}).get("content", "")
                except Exception as chat_err:
                    # Fallback to the generate endpoint for models that only implement completion.
                    response = ollama.generate(
                        model=selected_model,
                        prompt=prompt,
                        format="json",
                        options={"temperature": 0, "num_predict": 512}
                    )
                    raw_text = response.get("response", "")

                # The model should return a JSON string, but sometimes it may include extra text.
                # Attempt a direct JSON parse; if that fails, extract the first JSON block.
                try:
                    result = json.loads(raw_text, strict=False)
                except json.JSONDecodeError:
                    import re
                    match = re.search(r"\{.*\}", raw_text, re.DOTALL)
                    if not match:
                        raise ValueError("Model output does not contain valid JSON.")
                    result = json.loads(match.group(0), strict=False)

                required_fields = [
                    "device_id",
                    "problems",
                    "severity",
                    "recommended_action",
                    "explanation"
                ]

                if not isinstance(result, dict):
                    raise ValueError("Response must be a JSON object")

                if not all(field in result for field in required_fields):
                    raise ValueError("Missing required JSON fields")

                if result["device_id"] != row["device_id"]:
                    raise ValueError("Device identity mismatch")

                if not isinstance(result["problems"], list):
                    raise ValueError("Problems must be a list")

                allowed_problems = {
                    "HIGH_LATENCY",
                    "HIGH_PACKET_LOSS",
                    "LOW_BANDWIDTH",
                    "HIGH_CPU_USAGE",
                    "HIGH_MEMORY_USAGE",
                    "HIGH_DISK_USAGE",
                    "HIGH_JITTER",
                    "HIGH_TEMPERATURE",
                    "HIGH_ERROR_RATE",
                    "LINK_FAILURE"
                }

                if not all(
                    isinstance(problem, str)
                    and problem in allowed_problems
                    for problem in result["problems"]
                ):
                    raise ValueError(
                        f"Invalid problem classifications: "
                        f"{result['problems']!r}"
                    )

                if len(result["problems"]) != len(set(result["problems"])):
                    raise ValueError(
                        f"Duplicate problem classifications: "
                        f"{result['problems']!r}"
                    )

                if result["severity"] not in ["LOW", "MEDIUM", "HIGH"]:
                    raise ValueError("Invalid severity classification")

                if not isinstance(result["explanation"], str):
                    raise ValueError("Explanation must be a string")

                if not isinstance(result["recommended_action"], str):
                    raise ValueError("Recommended action must be a string")

                if not result["recommended_action"].strip():
                    raise ValueError("Recommended action cannot be empty")

                return result

            except Exception as error:

                last_error = error

                print(
                    f"Attempt {attempt + 1} failed: {error}"
                )

                if attempt < self.retry_limit:
                    time.sleep(1)

        raise RuntimeError(
            f"Diagnosis failed using {selected_model} "
            f"after {self.retry_limit + 1} attempts. "
            f"Last error: {last_error}"
        )
