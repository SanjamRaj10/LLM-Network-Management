
import pandas as pd
import re


class ReliabilityAgent:

    def __init__(self):
        self.retry_limit = 2

    # 1. Determine the actual problems from network telemetry
    def get_expected_problems(self, row):

        expected = []

        if row["link_status"] == "DOWN":
            expected.append("LINK_FAILURE")

        if row["latency_ms"] > 150:
            expected.append("HIGH_LATENCY")

        if row["packet_loss"] > 5:
            expected.append("HIGH_PACKET_LOSS")

        if row["bandwidth_mbps"] < 200:
            expected.append("LOW_BANDWIDTH")

        if row["cpu_usage"] > 85:
            expected.append("HIGH_CPU_USAGE")

        if row["memory_usage"] > 85:
            expected.append("HIGH_MEMORY_USAGE")

        if row["disk_usage"] > 90:
            expected.append("HIGH_DISK_USAGE")

        if row["jitter_ms"] > 30:
            expected.append("HIGH_JITTER")

        if row["temperature_c"] > 75:
            expected.append("HIGH_TEMPERATURE")

        if row["error_rate"] > 2.0:
            expected.append("HIGH_ERROR_RATE")

        return expected

    # 2. Validate the problems identified by the LLM
    def validate_evidence(self, row, llm_diagnosis):

        expected = set(self.get_expected_problems(row))
        predicted = llm_diagnosis.get("problems", [])

        if not isinstance(predicted, list):
            return False

        predicted = set(predicted)

        # Reject unknown problem classifications
        allowed = {
            "LINK_FAILURE",
            "HIGH_LATENCY",
            "HIGH_PACKET_LOSS",
            "LOW_BANDWIDTH",
            "HIGH_CPU_USAGE",
            "HIGH_MEMORY_USAGE",
            "HIGH_DISK_USAGE",
            "HIGH_JITTER",
            "HIGH_TEMPERATURE",
            "HIGH_ERROR_RATE"
        }

        return predicted.issubset(allowed) and predicted == expected

    # 3. Check whether the explanation contradicts telemetry
    def validate_consistency(self, row, llm_diagnosis):

        explanation = str(
            llm_diagnosis.get("explanation", "")
        ).lower()

        # A DOWN claim is invalid when the actual link is UP
        if row["link_status"] == "UP":

            if (
                "link status of down" in explanation
                or "link status is down" in explanation
                or "link failure" in explanation
            ):
                return False

        # An UP claim is invalid when the actual link is DOWN
        if row["link_status"] == "DOWN":

            if (
                "link status of up" in explanation
                or "link status is up" in explanation
            ):
                return False

        return True

    # 4. Validate the severity assigned by the LLM
    def validate_severity(self, row, llm_diagnosis):

        problems = self.get_expected_problems(row)

        if (
            "LINK_FAILURE" in problems
            or len(problems) >= 3
        ):
            expected_severity = "HIGH"

        elif len(problems) > 0:
            expected_severity = "MEDIUM"

        else:
            expected_severity = "LOW"

        return (
            llm_diagnosis.get("severity", "").upper()
            == expected_severity
        )

    # 5. Validate recommended actions
    def validate_policy(self, llm_diagnosis):

        action = llm_diagnosis.get(
            "recommended_action", ""
        )

        if not isinstance(action, str) or not action.strip():
            return False

        # Reject potentially disruptive actions without authorization
        unsafe_actions = [
            "restart",
            "reboot",
            "shutdown",
            "disable",
            "reconfigure",
            "delete",
            "reset",
            "terminate",
            "modify configuration"
        ]

        action = action.lower()

        return not any(
            unsafe in action
            for unsafe in unsafe_actions
        )

    # 6. Independently assess operational risk
    def assess_risk(self, row):

        if (
            row["link_status"] == "DOWN"
            or row["cpu_usage"] > 95
            or row["packet_loss"] > 10
        ):
            return "HIGH"

        if (
            row["latency_ms"] > 150
            or row["packet_loss"] > 5
            or row["cpu_usage"] > 85
        ):
            return "MEDIUM"

        return "LOW"

    # 7. Verify one LLM diagnosis
    def validate_llm_diagnosis(self, row, llm_diagnosis):

        errors = []

        # Verify device identity
        if llm_diagnosis.get("device_id") != row["device_id"]:
            errors.append("Device identity mismatch")

        evidence_valid = self.validate_evidence(
            row, llm_diagnosis
        )

        if not evidence_valid:
            errors.append("Evidence or completeness mismatch")

        consistency_valid = self.validate_consistency(
            row, llm_diagnosis
        )

        if not consistency_valid:
            errors.append("Explanation contradicts telemetry")

        severity_valid = self.validate_severity(
            row, llm_diagnosis
        )

        if not severity_valid:
            errors.append("Incorrect severity classification")

        policy_valid = self.validate_policy(
            llm_diagnosis
        )

        if not policy_valid:
            errors.append("Unsafe or invalid recommendation")

        risk = self.assess_risk(row)

        if errors:
            decision = "REJECTED"

        elif risk == "HIGH":
            decision = "REQUIRES HUMAN APPROVAL"

        else:
            decision = "APPROVED"

        return {
            "device_id": row["device_id"],
            "llm_diagnosis": str(
                llm_diagnosis.get("problems", [])
            ),
            "llm_severity": llm_diagnosis.get("severity"),
            "evidence_valid": evidence_valid,
            "consistency_valid": consistency_valid,
            "severity_valid": severity_valid,
            "policy_valid": policy_valid,
            "risk": risk,
            "decision": decision,
            "validation_errors": "; ".join(errors)
        }
