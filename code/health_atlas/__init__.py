"""Read-only client for Chicago community health open-data resources."""

from .client import ChicagoHealthAtlasClient, HealthAtlasAPIError

__all__ = ["ChicagoHealthAtlasClient", "HealthAtlasAPIError"]
