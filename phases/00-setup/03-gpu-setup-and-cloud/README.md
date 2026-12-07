# 00.03 GPU Setup & Cloud

Medí cuánto más rápida es la GPU de mi Mac que la CPU para multiplicar matrices, y calculé qué tamaño de modelo entra en su memoria.

## Qué construí

`benchmark.py`: multiplica dos matrices de 4000 × 4000 cinco veces en la GPU (MPS) y cinco en la CPU, y muestra el tiempo de cada vuelta.

## Resultados (MacBook Air M5, 16 GB)

| Tamaño | GPU (vueltas 2 a 5) | CPU (vueltas 2 a 5) | Gana |
|---|---|---|---|
| 4000 × 4000 | ~45 ms | ~75 ms | GPU, 1,7 veces más rápida |
| 100 × 100 | 0,3 a 0,7 ms | menos de 0,05 ms | CPU |

- La primera vuelta de la GPU siempre tarda más (entre 70 y 250 ms): es el costo de arranque. Por eso no cuenta.
- `gpu_check.py` del curso mide una sola vez y me dio la GPU 3 veces **más lenta**. Medido con varias vueltas, es 1,7 veces **más rápida**.

**Memoria:** de 16 GB, macOS deja usar 12,7 GB a la GPU. En fp16 eso alcanza para unos 6 mil millones de parámetros en teoría, y para 4 o 5 mil millones en la práctica. Un modelo de 7B solo entra cuantizado a 4 bits (unos 3,5 GB).

## Cómo correrlo

Abrí `benchmark.py` en VS Code con el intérprete del `.venv` y tocá ▶. Para probar un trabajo chico, cambiá `size = 4000` por `size = 100`.

## Lo que aprendí

- La GPU gana en trabajos grandes porque hace miles de multiplicaciones en paralelo. En trabajos chicos pierde, porque organizarla cuesta más que la cuenta. Por eso las redes se entrenan con lotes (*batches*).
- La CPU dirige el programa: le manda el trabajo a la GPU y sigue de largo. Para medir hay que esperarla con `synchronize()`.
- Memoria de un modelo ≈ parámetros × bytes por parámetro (fp32 = 4, fp16 = 2, 4 bits = 0,5). Entrenar necesita bastante más.

## Conceptos clave

- **Peso:** número que indica cuánto importa cada dato de entrada para una neurona. La neurona hace el producto punto entre la entrada y su vector de pesos. Entrenar una red es ajustar los pesos hasta que las respuestas salgan bien.
- **Parámetro:** cada número que el modelo aprende al entrenarse; casi todos son pesos. "Un modelo de 7B" quiere decir que tiene 7 mil millones de parámetros.
- **fp32 y fp16:** la precisión con la que se guarda cada número: 32 bits (4 bytes) o 16 bits (2 bytes). fp16 ocupa la mitad y casi no pierde exactitud, por eso se usa para correr modelos.
- **Cuantización:** guardar los pesos con todavía menos bits, por ejemplo 4 bits (medio byte). Ocupa mucho menos a cambio de perder un poco de calidad.
- **VRAM y memoria unificada:** una placa NVIDIA tiene su propia memoria (VRAM). En el Mac, la CPU y la GPU comparten la misma RAM, así que el límite es la RAM total.
- **CUDA y MPS:** la forma en que PyTorch usa la GPU: CUDA en placas NVIDIA, MPS en los chips de Apple.
- **Batch (lote):** un grupo de ejemplos que se procesan juntos, para que cada pedido a la GPU sea un trabajo grande.

## Errores que tuve

- Creí el resultado de una sola medición. Siempre: varias vueltas y descartar la primera.
