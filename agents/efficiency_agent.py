
import pandas as pd
import time


class EfficiencyAgent:

    def __init__(self):
        self.cache = {}
        self.diagnosis_cache = {}
        self.total_requests = 0
        self.cache_hits = 0

    # Generate a unique key for each network condition
    def generate_cache_key(self, row):

        return (
            row["device_id"],
            row["latency_ms"],
            row["packet_loss"],
            row["bandwidth_mbps"],
            row["cpu_usage"],
            row["memory_usage"],
            row["disk_usage"],
            row["jitter_ms"],
            row["temperature_c"],
            row["error_rate"],
            row["link_status"]
        )

    # Decide whether a network record needs LLM processing
    def select_processing_method(self, row):

        if (
            row["latency_ms"] <= 150
            and row["packet_loss"] <= 5
            and row["bandwidth_mbps"] >= 200
            and row["cpu_usage"] <= 85
            and row["memory_usage"] <= 85
            and row["disk_usage"] <= 90
            and row["jitter_ms"] <= 30
            and row["temperature_c"] <= 75
            and row["error_rate"] <= 2.0
            and row["link_status"] == "UP"
        ):
            return "RULE_BASED"

        number_of_problems = sum([
            row["latency_ms"] > 150,
            row["packet_loss"] > 5,
            row["bandwidth_mbps"] < 200,
            row["cpu_usage"] > 85,
            row["memory_usage"] > 85,
            row["disk_usage"] > 90,
            row["jitter_ms"] > 30,
            row["temperature_c"] > 75,
            row["error_rate"] > 2.0,
            row["link_status"] == "DOWN"
        ])

        if (
            row["link_status"] == "DOWN"
            or row["cpu_usage"] > 95
            or row["packet_loss"] > 10
            or number_of_problems >= 3
        ):
            return "LARGE_LLM"

        return "SMALL_MODEL"

    # Route network records
    def route_requests(self, network):

        results = []

        start_time = time.perf_counter()

        for _, row in network.iterrows():

            self.total_requests += 1

            cache_key = self.generate_cache_key(row)

            if cache_key in self.cache:

                self.cache_hits += 1

                result = self.cache[cache_key].copy()
                result["processing_method"] = "CACHE"

            else:

                method = self.select_processing_method(row)

                result = {
                    "device_id": row["device_id"],
                    "processing_method": method
                }

                self.cache[cache_key] = result.copy()

            results.append(result)

        processing_time = time.perf_counter() - start_time

        return pd.DataFrame(results), processing_time

    # Display efficiency statistics
    def display_report(self, processing_time):

        print("\nEFFICIENCY AGENT REPORT")
        print("=======================")

        print("Total requests:", self.total_requests)
        print("Cache hits:", self.cache_hits)

        hit_rate = (
            self.cache_hits / self.total_requests * 100
            if self.total_requests > 0 else 0
        )

        print("Cache hit rate:", round(hit_rate, 2), "%")

        print(
            "Processing time:",
            round(processing_time * 1000, 3),
            "milliseconds"
        )
