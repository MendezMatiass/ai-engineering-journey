from datasets import load_dataset  # la función que baja datasets del Hub

# baja el dataset (la primera vez) o lo lee de la caché (las siguientes)
ds = load_dataset("cornell-movie-review-data/rotten_tomatoes")

print(ds)  # muestra los splits que trae y cuántas filas tiene cada uno
print(ds["train"][0])  # la primera reseña del split de train

# recorre las primeras 3 reseñas del train y muestra la etiqueta y el texto
for fila in ds["train"].select(range(3)):
    print(fila["label"], "→", fila["text"])
