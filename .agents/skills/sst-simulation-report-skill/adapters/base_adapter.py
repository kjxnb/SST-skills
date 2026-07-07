"""Base adapter contract for result generation backends."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class BaseSimulationAdapter(ABC):
	"""Contract for adapters that generate or import simulation results."""

	@abstractmethod
	def generate_result(self, case_row: dict[str, Any], project_meta: dict[str, Any]) -> pd.DataFrame:
		"""Generate a result dataframe for a single case."""
