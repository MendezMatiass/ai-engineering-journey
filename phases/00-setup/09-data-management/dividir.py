from datasets import load_dataset

ds = load_dataset(
    "cornell-movie-review-data/rotten_tomatoes", split="train"
)  # solo la pila train

# 1er corte: separa el 20% (que después será validation + test)
corte1 = ds.train_test_split(test_size=0.2, seed=42)
train = corte1["train"]

# 2do corte: ese 20% se parte a la mitad → 10% validation y 10% test
corte2 = corte1["test"].train_test_split(test_size=0.5, seed=42)
val = corte2["train"]
test = corte2["test"]

print(f"Train: {len(train)}  Val: {len(val)}  Test: {len(test)}")
print("Primera reseña del test:", test[0]["text"][:60])  # los primeros 60 caracteres
