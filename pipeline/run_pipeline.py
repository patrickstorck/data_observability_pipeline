from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


DATA_DIR = Path("data")
LOGS_DIR = Path("logs")
CHARTS_DIR = Path("charts")

LOGS_DIR.mkdir(exist_ok=True)
CHARTS_DIR.mkdir(exist_ok=True)


def load_batches() -> list[Path]:
    files = sorted(DATA_DIR.glob("batch_*.csv"))
    return files


def analyze_batches(files: list[Path]) -> pd.DataFrame:
    records: list[dict] = []

    baseline_mean = None
    baseline_std = None
    prev_arrival = None

    for f in files:
        df = pd.read_csv(f)
        batch_number = int(f.stem.split("_")[1])

        row_count = len(df)
        mean_value = df["value"].mean()
        std_value = df["value"].std()

        arrival_ts = pd.to_datetime(df["arrival_ts"].iloc[0])
        freshness_ok = True
        freshness_gap_minutes = None

        if prev_arrival is not None:
            gap = arrival_ts - prev_arrival
            freshness_gap_minutes = gap.total_seconds() / 60.0
            # se passou de 90 minutos, consideramos problema de fresheness
            if freshness_gap_minutes > 90:
                freshness_ok = False

        prev_arrival = arrival_ts

        volume_ok = 800 <= row_count <= 1200

        if baseline_mean is None:
            baseline_mean = mean_value
            baseline_std = std_value if std_value > 0 else 1.0
            distribution_ok = True
            z_score = 0.0
        else:
            z_score = abs(mean_value - baseline_mean) / baseline_std
            distribution_ok = z_score <= 3.0

        anomaly_flags = {
            "freshness_ok": freshness_ok,
            "volume_ok": volume_ok,
            "distribution_ok": distribution_ok,
        }

        record = {
            "batch": batch_number,
            "rows": row_count,
            "mean_value": mean_value,
            "std_value": std_value,
            "arrival_ts": arrival_ts,
            "freshness_gap_min": freshness_gap_minutes,
            "z_score_mean": z_score,
        }
        record.update(anomaly_flags)

        records.append(record)

    results = pd.DataFrame(records).sort_values("batch")
    return results


def save_results(results: pd.DataFrame) -> None:
    out_path = LOGS_DIR / "results.csv"
    results.to_csv(out_path, index=False)
    print(f"Resultados salvos em {out_path}")


def plot_volume(results: pd.DataFrame) -> None:
    plt.figure()
    plt.plot(results["batch"], results["rows"], marker="o")
    plt.xlabel("Batch")
    plt.ylabel("Quantidade de linhas")
    plt.title("Volume de registros por batch")
    out_path = CHARTS_DIR / "volume_por_batch.png"
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    print(f"Gráfico de volume salvo em {out_path}")


def plot_mean(results: pd.DataFrame) -> None:
    plt.figure()
    plt.plot(results["batch"], results["mean_value"], marker="o")
    plt.xlabel("Batch")
    plt.ylabel("Média da coluna value")
    plt.title("Média da coluna value por batch")
    out_path = CHARTS_DIR / "media_por_batch.png"
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    print(f"Gráfico de média salvo em {out_path}")


def main() -> None:
    files = load_batches()
    if not files:
        print("Nenhum arquivo encontrado em data/. Gere os batches primeiro.")
        return

    results = analyze_batches(files)
    print("\nResultados por batch:")
    print(
        results[
            [
                "batch",
                "rows",
                "mean_value",
                "freshness_gap_min",
                "z_score_mean",
                "freshness_ok",
                "volume_ok",
                "distribution_ok",
            ]
        ]
    )

    save_results(results)
    plot_volume(results)
    plot_mean(results)


if __name__ == "__main__":
    main()
