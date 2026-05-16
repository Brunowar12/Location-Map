from abc import ABC, abstractmethod
from io import StringIO
import json

import pandas as pd


class BaseExportStrategy(ABC):
    content_type: str
    file_extension: str

    @abstractmethod
    def export(self, data: list[dict]) -> bytes:
        pass


class CSVExportStrategy(BaseExportStrategy):
    content_type = 'text/csv'
    file_extension = 'csv'

    def export(self, data: list[dict]) -> bytes:
        df = pd.DataFrame(data)
        buffer = StringIO()
        df.to_csv(buffer, index=False)
        return buffer.getvalue().encode('utf-8')


class JSONExportStrategy(BaseExportStrategy):
    content_type = 'application/json'
    file_extension = 'json'

    def export(self, data: list[dict]) -> bytes:
        return json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
            default=str,
        ).encode('utf-8')