"""
Función de limpieza de texto.

Se usa en DOS lugares y debe ser la misma en ambos:
  1. En el notebook, para limpiar las preguntas antes de entrenar.
  2. En app.py, para limpiar lo que escribe el usuario antes de predecir.
Si el texto se limpiara distinto en cada lugar, el modelo recibiría
palabras diferentes a las que vio al entrenar y se equivocaría.
"""
import re
import unicodedata


def limpiar_texto(texto: str) -> str:
    """Pasa a minúsculas, quita acentos y signos, y deja un solo espacio entre palabras."""
    texto = str(texto).lower()                                  # "Cómo" -> "cómo"
    texto = unicodedata.normalize("NFD", texto)                 # separa la letra de su acento
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn" or c == "̃")
    texto = unicodedata.normalize("NFC", texto)                 # vuelve a unir (conserva la ñ)
    texto = re.sub(r"[^a-z0-9ñ\s]", " ", texto)                 # quita ¿?¡!.,: etc.
    texto = re.sub(r"\s+", " ", texto).strip()                  # espacios dobles -> uno
    return texto
