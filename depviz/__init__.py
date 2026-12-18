"""Позволяет запускать python -m depviz из корня без установки пакета."""

from src.depviz import __path__, __version__

__all__ = ["__path__", "__version__"]
