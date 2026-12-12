import random
import pandas as pd

random.seed(42)

NUM_ROWS = 1000

DEVICE_TYPES = ["Router", "Switch", "Firewall", "Gateway"]
SUBNETS = ["192.168.1", "192.168.10", "10.0.0", "10.1.5", "172.16.0", "172.16.2"]


def make_normal_row(device_id, src_ip, dst_ip):
    return {
        "device_id": device_id,
        "source_ip": src_ip,
        "destination_ip": dst_ip,
        "latency_ms": random.randint(5, 80),
        "packet_loss": round(random.uniform(0.0, 1.5), 2),
        "bandwidth_mbps": random.randint(700, 1000),
        "cpu_usage": random.randint(15, 65),
        "memory_usage": random.randint(20, 65),
        "disk_usage": random.randint(20, 70),
        "jitter_ms": random.randint(1, 15),
        "temperature_c": random.randint(35, 60),
        "error_rate": round(random.uniform(0.0, 0.5), 2),
        "link_status": "UP",
        "log_message": random.choice([
            "Normal network operation",
            "Network operating normally",
            "Routine health check passed"
        ])
    }


def make_moderate_fault_row(device_id, src_ip, dst_ip):
    fault_kind = random.choice([
        "latency", "loss", "cpu", "bandwidth",
        "memory", "disk", "jitter", "temperature", "error_rate"
    ])
    latency = random.randint(160, 290) if fault_kind == "latency" else random.randint(15, 120)
    packet_loss = round(random.uniform(5.5, 9.8), 2) if fault_kind == "loss" else round(random.uniform(0.1, 3.0), 2)
    bandwidth = random.randint(80, 180) if fault_kind == "bandwidth" else random.randint(350, 850)
    cpu = random.randint(86, 94) if fault_kind == "cpu" else random.randint(30, 75)
    memory = random.randint(86, 95) if fault_kind == "memory" else random.randint(30, 75)
    disk = random.randint(91, 98) if fault_kind == "disk" else random.randint(25, 75)
    jitter = random.randint(35, 70) if fault_kind == "jitter" else random.randint(2, 20)
    temperature = random.randint(76, 88) if fault_kind == "temperature" else random.randint(40, 68)
    error_rate = round(random.uniform(2.5, 6.0), 2) if fault_kind == "error_rate" else round(random.uniform(0.0, 1.0), 2)

    messages = {
        "latency": "Elevated network latency observed",
        "loss": "Moderate packet loss detected",
        "cpu": "High CPU utilization on device",
        "bandwidth": "Low available bandwidth detected",
        "memory": "High memory utilization on device",
        "disk": "Disk usage approaching capacity",
        "jitter": "High network jitter observed",
        "temperature": "Elevated device temperature warning",
        "error_rate": "Interface CRC error rate elevated"
    }

    return {
        "device_id": device_id,
        "source_ip": src_ip,
        "destination_ip": dst_ip,
        "latency_ms": latency,
        "packet_loss": packet_loss,
        "bandwidth_mbps": bandwidth,
        "cpu_usage": cpu,
        "memory_usage": memory,
        "disk_usage": disk,
        "jitter_ms": jitter,
        "temperature_c": temperature,
        "error_rate": error_rate,
        "link_status": "UP",
        "log_message": messages[fault_kind]
    }


def make_severe_fault_row(device_id, src_ip, dst_ip):
    link_down = random.random() < 0.45
    latency = random.randint(220, 500)
    packet_loss = round(random.uniform(10.5, 25.0), 2)
    bandwidth = random.randint(20, 150)
    cpu = random.randint(90, 99)
    memory = random.randint(88, 99)
    disk = random.randint(85, 99)
    jitter = random.randint(40, 120)
    temperature = random.randint(78, 95)
    error_rate = round(random.uniform(3.0, 10.0), 2)
    link_status = "DOWN" if link_down else "UP"
    log_message = (
        "Critical link failure detected"
        if link_down
        else "Severe multi-metric degradation detected"
    )

    return {
        "device_id": device_id,
        "source_ip": src_ip,
        "destination_ip": dst_ip,
        "latency_ms": latency,
        "packet_loss": packet_loss,
        "bandwidth_mbps": bandwidth,
        "cpu_usage": cpu,
        "memory_usage": memory,
        "disk_usage": disk,
        "jitter_ms": jitter,
        "temperature_c": temperature,
        "error_rate": error_rate,
        "link_status": link_status,
        "log_message": log_message
    }


def main():
    devices = [
        f"{random.choice(DEVICE_TYPES)}_{i:02d}"
        for i in range(1, 61)
    ]

    data = []
    for _ in range(NUM_ROWS):
        if data and random.random() < 0.15:
            data.append(random.choice(data).copy())
            continue

        device_id = random.choice(devices)
        subnet = random.choice(SUBNETS)
        src_host = random.randint(2, 120)
        dst_host = random.randint(121, 250)
        src_ip = f"{subnet}.{src_host}"
        dst_ip = f"{subnet}.{dst_host}"

        roll = random.random()
        if roll < 0.55:
            row = make_normal_row(device_id, src_ip, dst_ip)
        elif roll < 0.80:
            row = make_moderate_fault_row(device_id, src_ip, dst_ip)
        else:
            row = make_severe_fault_row(device_id, src_ip, dst_ip)

        data.append(row)

    df = pd.DataFrame(data)
    df.to_csv("network_data.csv", index=False)

    print("Network dataset generated successfully!")
    print(df.head(10).to_string(index=False))
    print("\nDataset shape:", df.shape)


if __name__ == "__main__":
    main()
