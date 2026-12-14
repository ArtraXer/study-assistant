import psutil

from app.embedding import embed_passages

proceso = psutil.Process()
print("Antes de cargar el modelo:", proceso.memory_info().rss // 1024 // 1024, "MB")

embed_passages(["texto de prueba para medir memoria " * 40] * 20)

print("Después de embeber 20 textos:", proceso.memory_info().rss // 1024 // 1024, "MB")