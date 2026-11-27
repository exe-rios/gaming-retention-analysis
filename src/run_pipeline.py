"""Punto de entrada único del pipeline: limpieza ETL + generación de gráficos."""

from src.clean_data import main as run_clean
from src.generate_charts import main as run_charts


def main() -> None:
    run_clean()
    run_charts()
    print("\nPipeline ejecutado correctamente de principio a fin.")


if __name__ == "__main__":
    main()
