import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd


def generate_batch(batch_number: int, anomaly: str | None = None) -> None:
    os.makedirs("data", exist_ok=True)

    base_size = 1000
    size = base_size

    if anomaly == "low_volume":
        size = 300

    # horário base: 2024-01-01 10:00, e cada batch +1h
    base_ts = datetime(2024, 1, 1, 10, 0, 0)
    expected_ts = base_ts + timedelta(hours=batch_number - 1)

    # atraso para simular problema de fresheness
    if anomaly == "freshness":
        arrival_ts = expected_ts + timedelta(hours=4)
    else:
        arrival_ts = expected_ts

    data = pd.DataFrame(
        {
            "id": np.arange(size),
            "value": np.random.normal(50, 10, size),
            "batch": batch_number,
            "arrival_ts": arrival_ts.isoformat(),
        }
    )

    if anomaly == "distribution":
        data["value"] = np.random.normal(120, 30, size)

    file_path = f"data/batch_{batch_number}.csv"
    data.to_csv(file_path, index=False)
    print(f"Criado {file_path} | anomaly={anomaly or 'none'} | size={size}")


def main() -> None:
    generate_batch(1)
    generate_batch(2)
    generate_batch(3)
    generate_batch(4, anomaly="freshness")
    generate_batch(5, anomaly="low_volume")
    generate_batch(6, anomaly="distribution")


if __name__ == "__main__":
    main()
