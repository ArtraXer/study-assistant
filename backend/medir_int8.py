import psutil
from fastembed import TextEmbedding
from fastembed.common.model_description import ModelSource, PoolingType

TextEmbedding.add_custom_model(
    model="local/multilingual-minilm-int8",
    pooling=PoolingType.MEAN,
    normalization=True,
    sources=ModelSource(hf="Xenova/paraphrase-multilingual-MiniLM-L12-v2"),
    dim=384,
    model_file="onnx/model_quantized.onnx",
)

proceso = psutil.Process()
print("Antes de cargar:", proceso.memory_info().rss // 1024 // 1024, "MB")

modelo = TextEmbedding("local/multilingual-minilm-int8", threads=1)
print("Modelo cargado:", proceso.memory_info().rss // 1024 // 1024, "MB")

list(modelo.embed(["texto de prueba para medir memoria " * 40] * 20, batch_size=16))
print("Tras embeber 20 textos:", proceso.memory_info().rss // 1024 // 1024, "MB")