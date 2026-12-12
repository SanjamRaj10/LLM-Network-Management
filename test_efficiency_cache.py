
import pandas as pd

from agents.efficiency_agent import EfficiencyAgent


def main():

    # Load the already-sanitized network data
    df = pd.read_csv("sanitized_network_data.csv")

    # Select DEVICE_2, which requires LLM processing
    device = df.iloc[[1]].copy()

    # Repeat the exact same network condition three times
    repeated_data = pd.concat(
        [device, device, device],
        ignore_index=True
    )

    efficiency_agent = EfficiencyAgent()

    routing_report, processing_time = (
        efficiency_agent.route_requests(repeated_data)
    )

    print("\n========== CACHE TEST ==========\n")
    print(routing_report.to_string(index=False))

    efficiency_agent.display_report(processing_time)

    assert efficiency_agent.total_requests == 3
    assert efficiency_agent.cache_hits == 2

    assert routing_report["processing_method"].tolist() == [
        "LARGE_LLM",
        "CACHE",
        "CACHE"
    ]

    print("\nCACHE ROUTING TEST PASSED!")


if __name__ == "__main__":
    main()
