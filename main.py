
import pandas as pd
import time

from pathlib import Path

from agents.privacy_agent import PrivacyAgent
from agents.reliability_agent import ReliabilityAgent
from agents.efficiency_agent import EfficiencyAgent
from agents.llm_diagnosis_agent import LLMDiagnosisAgent


BASE_DIR = Path(__file__).resolve().parent


def main():

    print("\n========== NETWORK MANAGEMENT FRAMEWORK ==========\n")

    # Load original network data
    df = pd.read_csv(BASE_DIR / "network_data.csv")

    # STEP 1: Privacy Agent
    print("\n[1] Executing Privacy Agent...")

    privacy_agent = PrivacyAgent()
    sanitized_data = privacy_agent.process_data(df)

    sanitized_data.to_csv(
        BASE_DIR / "sanitized_network_data.csv",
        index=False
    )

    print("Sanitized dataset saved successfully!")

    # STEP 2: Efficiency Agent
    print("\n[2] Executing Efficiency Agent...")

    efficiency_agent = EfficiencyAgent()

    routing_report, routing_time = (
        efficiency_agent.route_requests(sanitized_data)
    )

    print("\nPROCESSING ROUTES")
    print("=================")
    print(routing_report.to_string(index=False))

    # STEP 3: LLM Diagnosis and Reliability Validation
    print("\n[3] Executing LLM Diagnosis and Reliability Agents...")

    llm_agent = LLMDiagnosisAgent()
    reliability_agent = ReliabilityAgent()

    diagnosis_results = []
    validation_results = []

    llm_start = time.perf_counter()

    for index, row in sanitized_data.iterrows():

        route = routing_report.iloc[index]["processing_method"]

        print(
            "\nAnalyzing",
            row["device_id"],
            "using",
            route
        )

        # Cache entries reuse previously validated results
        cache_key = efficiency_agent.generate_cache_key(row)

        if route == "CACHE":

            cached = efficiency_agent.diagnosis_cache[cache_key]

            llm_result = cached["llm_result"]
            validation = cached["validation"]

            print("Using cached diagnosis.")

        elif route == "RULE_BASED":

            llm_result = {
                "device_id": row["device_id"],
                "problems": [],
                "severity": "LOW",
                "recommended_action": "Continue routine network monitoring.",
                "explanation": "All monitored parameters are within the configured normal thresholds."
            }

            validation = reliability_agent.validate_llm_diagnosis(
                row, llm_result
            )

        else:

            selected_model = (
                "qwen2.5:0.5b" if route == "SMALL_MODEL" else "qwen2.5:3b"
            )
            llm_result = llm_agent.diagnose(row, model=selected_model)
            llm_result = privacy_agent.screen_output(llm_result)

            validation = reliability_agent.validate_llm_diagnosis(
                row, llm_result
            )

        # Store completed results for future cache reuse
        efficiency_agent.diagnosis_cache[cache_key] = {
            "llm_result": llm_result,
            "validation": validation
        }

        diagnosis_results.append(llm_result)
        validation_results.append(validation)

        print("Diagnosis:", llm_result["problems"])
        print("Validation decision:", validation["decision"])

    llm_time = time.perf_counter() - llm_start

    # Save diagnosis report
    diagnosis_report = pd.DataFrame(diagnosis_results)

    diagnosis_report.to_csv(
        BASE_DIR / "llm_diagnosis_report.csv",
        index=False
    )

    # Save reliability validation report
    reliability_report = pd.DataFrame(validation_results)

    reliability_report.to_csv(
        BASE_DIR / "reliability_report.csv",
        index=False
    )

    print("\nRELIABILITY VALIDATION REPORT")
    print("=============================")
    print(reliability_report.to_string(index=False))

    # STEP 4: Save Efficiency Report
    efficiency_report = routing_report.copy()

    efficiency_report["decision"] = reliability_report["decision"]
    efficiency_report["risk"] = reliability_report["risk"]

    efficiency_report.to_csv(
        BASE_DIR / "efficiency_report.csv",
        index=False
    )

    print("\nEFFICIENCY REPORT")
    print("=================")
    print(efficiency_report.to_string(index=False))

    print("\nEFFICIENCY STATISTICS")
    print("=====================")

    print("Total requests:", efficiency_agent.total_requests)
    print("Cache hits:", efficiency_agent.cache_hits)

    hit_rate = (
        efficiency_agent.cache_hits /
        efficiency_agent.total_requests * 100
        if efficiency_agent.total_requests > 0 else 0
    )

    print("Cache hit rate:", round(hit_rate, 2), "%")
    print("Routing time:", round(routing_time * 1000, 3), "ms")
    print("Diagnosis and validation time:", round(llm_time, 3), "seconds")
    print("Output privacy redactions:", privacy_agent.output_redactions)

    print("\nReports saved:")
    print("- sanitized_network_data.csv")
    print("- llm_diagnosis_report.csv")
    print("- reliability_report.csv")
    print("- efficiency_report.csv")

    print("\n========== FRAMEWORK EXECUTION COMPLETED ==========")


if __name__ == "__main__":
    main()
