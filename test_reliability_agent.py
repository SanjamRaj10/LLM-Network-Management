
import pandas as pd

from agents.llm_diagnosis_agent import LLMDiagnosisAgent
from agents.reliability_agent import ReliabilityAgent


# Load sanitized network data
df = pd.read_csv("sanitized_network_data.csv")

# Initialize both agents
llm_agent = LLMDiagnosisAgent()
reliability_agent = ReliabilityAgent()

# Select DEVICE_2
row = df.iloc[1]

print("\n========== RELIABILITY VALIDATION ==========\n")

# Obtain diagnosis from the LLM
llm_result = llm_agent.diagnose(row)

print("LLM Diagnosis:")
print(llm_result)

# Independently validate the diagnosis
validation = reliability_agent.validate_llm_diagnosis(
    row, llm_result
)

print("\nRELIABILITY AGENT RESULT")
print("========================")

for key, value in validation.items():
    print(f"{key}: {value}")

print("\n============================================")
