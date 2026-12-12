
import pandas as pd

from agents.efficiency_agent import EfficiencyAgent
from agents.llm_diagnosis_agent import LLMDiagnosisAgent
from agents.reliability_agent import ReliabilityAgent


def main():

    df = pd.read_csv("sanitized_network_data.csv")

    # Select DEVICE_2, which requires LLM processing
    row = df.iloc[1]

    efficiency_agent = EfficiencyAgent()
    llm_agent = LLMDiagnosisAgent()
    reliability_agent = ReliabilityAgent()

    cache_key = efficiency_agent.generate_cache_key(row)

    print("\n========== DIAGNOSIS CACHE TEST ==========\n")

    # First request: call the LLM
    if cache_key not in efficiency_agent.diagnosis_cache:

        print("First request: Calling LLM...")

        diagnosis = llm_agent.diagnose(row)

        validation = reliability_agent.validate_llm_diagnosis(
            row, diagnosis
        )

        efficiency_agent.diagnosis_cache[cache_key] = {
            "llm_result": diagnosis,
            "validation": validation
        }

    # Second request: reuse the cached result
    print("\nSecond request: Checking cache...")

    if cache_key in efficiency_agent.diagnosis_cache:

        cached = efficiency_agent.diagnosis_cache[cache_key]

        diagnosis = cached["llm_result"]
        validation = cached["validation"]

        efficiency_agent.cache_hits += 1

        print("Cached diagnosis reused successfully!")

    print("\nDiagnosis:", diagnosis["problems"])
    print("Validation:", validation["decision"])
    print("Cache hits:", efficiency_agent.cache_hits)

    assert efficiency_agent.cache_hits == 1
    assert cache_key in efficiency_agent.diagnosis_cache

    print("\nDIAGNOSIS CACHE TEST PASSED!")


if __name__ == "__main__":
    main()
