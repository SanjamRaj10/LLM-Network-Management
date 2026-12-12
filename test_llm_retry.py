
import pandas as pd

from agents.llm_diagnosis_agent import LLMDiagnosisAgent


def main():

    df = pd.read_csv("sanitized_network_data.csv")

    # Select DEVICE_2
    row = df.iloc[1]

    agent = LLMDiagnosisAgent()

    print("\n========== LLM RETRY TEST ==========\n")

    result = agent.diagnose(row)

    print("\nFINAL DIAGNOSIS")
    print("===============")
    print(result)

    print("\nRETRY TEST COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
