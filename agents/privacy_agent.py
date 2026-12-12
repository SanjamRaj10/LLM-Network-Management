
import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class PrivacyAgent:

    def __init__(self):
        self.device_mapping = {}
        self.output_redactions = 0

    # 1. Detect IPv4 addresses
    def detect_ip_addresses(self, text):
        pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        return re.findall(pattern, str(text))

    # 2. Detect credentials and secret tokens
    def detect_secrets(self, text):
        pattern = r"(?i)\b(password|token|api_key|secret)\s*[:=]\s*\S+"
        return re.findall(pattern, str(text))

    # 3. Redact sensitive information
    def redact_sensitive_data(self, text):
        text = str(text)

        ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        text = re.sub(ip_pattern, "[REDACTED_IP]", text)

        secret_pattern = r"(?i)\b(password|token|api_key|secret)\s*[:=]\s*\S+"
        text = re.sub(secret_pattern, "[REDACTED_SECRET]", text)

        return text

    # 4. Pseudonymize device identifiers
    def pseudonymize_device(self, device_id):

        if device_id not in self.device_mapping:
            new_id = f"DEVICE_{len(self.device_mapping) + 1}"
            self.device_mapping[device_id] = new_id

        return self.device_mapping[device_id]

    # 5. Process the complete dataset
    def process_data(self, data):

        processed = data.copy()

        ip_count = 0
        secret_count = 0

        for column in ["source_ip", "destination_ip", "log_message"]:
            for value in processed[column]:
                ip_count += len(self.detect_ip_addresses(value))
                secret_count += len(self.detect_secrets(value))

        processed["device_id"] = processed["device_id"].apply(
            self.pseudonymize_device
        )

        for column in ["source_ip", "destination_ip"]:
            processed[column] = "[REDACTED_IP]"

        processed["log_message"] = processed["log_message"].apply(
            self.redact_sensitive_data
        )

        allowed_columns = [
            "device_id",
            "latency_ms",
            "packet_loss",
            "bandwidth_mbps",
            "cpu_usage",
            "memory_usage",
            "disk_usage",
            "jitter_ms",
            "temperature_c",
            "error_rate",
            "link_status",
            "log_message"
        ]

        processed = processed[allowed_columns]

        print("\nPRIVACY AGENT REPORT")
        print("--------------------")
        print("IP addresses detected:", ip_count)
        print("Secret patterns detected:", secret_count)
        print("Device identifiers pseudonymized:", len(self.device_mapping))
        print("Original columns:", len(data.columns))
        print("Remaining columns:", len(processed.columns))

        return processed

    # 6. Screen LLM output before saving/displaying
    def screen_output(self, llm_result):
        """Redact any IP addresses or secret patterns from LLM output text."""
        screened = llm_result.copy()

        for field in ("explanation", "recommended_action"):
            value = str(screened.get(field, ""))
            redacted = self.redact_sensitive_data(value)
            if redacted != value:
                self.output_redactions += 1
            screened[field] = redacted

        return screened
