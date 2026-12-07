import time
import torch

size =4000
a = torch.randn(size, size)
b = torch.randn(size, size)

a_gpu = a.to("mps")
b_gpu = b.to("mps")

for i in range(5):
	start = time.time()	#anota la hora exacta, que es cuando arranca el crono
	c_gpu = a_gpu @ b_gpu   #multiplicacion de matrices, simbolo @ para eso
	torch.mps.synchronize() #"espera a que la gpu termine de verdad"
	tiempo = time.time() - start   #la hora de ahora menos la de antes, da lo que tardo
	print(f"GPU vuelta {i + 1}: {tiempo * 1000:.1f} ms") #imprimimos, 1f deja un solo decimal

for i in range(5):
	start = time.time()
	c_cpu = a @ b
	tiempo = time.time() - start
	print(f"CPU vuelta {i + 1}: {tiempo * 1000:.1f} ms")
