
import pandas as pd
import time

from agents.llm_diagnosis_agent import LLMDiagnosisAgent
from agents.reliability_agent import ReliabilityAgent


def main():

    df = pd.read_csv("sanitized_network_data.csv")

    # Select DEVICE_2, which has three known network problems
    row = df.iloc[1]

    llm_agent = LLMDiagnosisAgent()
    reliability_agent = ReliabilityAgent()

    models = [
        "qwen2.5:0.5b",
        "qwen2.5:3b"
    ]

    print("\n========== MODEL COMPARISON ==========\n")

    for model in models:

        print("\nTesting model:", model)
        print("------------------------------")

        start_time = time.perf_counter()

        try:

            diagnosis = llm_agent.diagnose(
                row,
                model=model
            )

            elapsed = time.perf_counter() - start_time

            print("\nRAW MODEL RESPONSE:")
            print(diagnosis)

            print("\nPROBLEMS FIELD TYPE:")
            print(type(diagnosis["problems"]))

            print("\nPROBLEMS FIELD CONTENT:")
            print(diagnosis["problems"])

            validation = (
                reliability_agent.validate_llm_diagnosis(
                    row, diagnosis
                )
            )

            print("\nDetected problems:")
            print(diagnosis["problems"])

            print("LLM severity:", diagnosis["severity"])
            print("Reliability decision:", validation["decision"])
            print("Evidence valid:", validation["evidence_valid"])
            print("Consistency valid:", validation["consistency_valid"])
            print("Execution time:", round(elapsed, 3), "seconds")

        except Exception as error:

            print("Model test failed:", error)

    print("\n========== COMPARISON COMPLETED ==========")


if __name__ == "__main__":
    main()

