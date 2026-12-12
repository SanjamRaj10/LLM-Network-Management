
import pandas as pd

from agents.llm_diagnosis_agent import LLMDiagnosisAgent


def main():

    df = pd.read_csv("sanitized_network_data.csv")

    llm_agent = LLMDiagnosisAgent()

    print("\n========== LLM NETWORK DIAGNOSIS ==========\n")

    row = df.iloc[1]

    print("Sending telemetry to Qwen...")
    result = llm_agent.diagnose(row)

    print("\nLLM Diagnosis:")
    print(result)

    print("\n===========================================\n")


if __name__ == "__main__":
    main()
