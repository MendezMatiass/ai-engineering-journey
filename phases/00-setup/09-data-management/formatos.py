import os  # para medir el tamaño de los archivos
from datasets import load_dataset

ds = load_dataset("cornell-movie-review-data/rotten_tomatoes")  # sale de la caché
muestra = ds["train"].select(range(500))  # las primeras 500 reseñas del train

os.makedirs("datos", exist_ok=True)  # crea la carpeta datos/ (si ya existe, no falla)

# guarda las mismas 500 reseñas en los tres formatos
muestra.to_csv("datos/muestra.csv")
muestra.to_json("datos/muestra.json")
muestra.to_parquet("datos/muestra.parquet")

# mide y compara: getsize devuelve el tamaño en bytes
for nombre in ["muestra.csv", "muestra.json", "muestra.parquet"]:
    bytes_ = os.path.getsize(f"datos/{nombre}")
    print(f"{nombre:18} {bytes_:>8,} bytes")
