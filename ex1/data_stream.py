# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    data_stream.py                                     :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: asuarez <asuarez@student.42.fr>            +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/12/11 17:12:37 by asuarez           #+#    #+#              #
#    Updated: 2026/12/11 18:06:07 by asuarez          ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

'allows to register new data procesor to the dstream'
'allows to analyze each one and send to the apropiate one '
'Error is handled if no data processor can handle an element'
'print stats '

from abc import ABC, abstractmethod
from typing import Any


class DataStream():
    def __init__(self):
        self.procesor = []

    def register_processor(self, proc: DataProcessor) -> None:
        if not isinstance(proc, DataProcessor):
            raise TypeError("Expected a DataProcessor instance")
        self.processors.append(proc)

    def process_stream(self, stream: list[typing.Any]) -> None:
        for item in stream:
            found = False

            for proc in self.processors:
                if proc.validate(item):
                    proc.ingest(item)
                    found = True
                    break

            if not found:
                print(f"No processor found for: {item}")

    def print_processors_stats(self) -> None:
        for proc in self.processors:
            print(type(proc).__name__)
            print("Processed:", proc.processed_count)
            print("Extracted:", proc.extracted_count)
            print("Remaining:", len(proc.data))


class DataProcessor(ABC):
    def __init__(self):
        self.data = []
        self.rank = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if not self.data:
            raise IndexError("No data available")
        result = (self.rank, self.data.pop(0))
        self.rank += 1
        return result

    def _check_and_store(self, data: Any, accepted_types: tuple) -> None:
        if isinstance(data, list):
            if not all(isinstance(item, accepted_types) for item in data):
                raise ValueError("Invalid data")
            self.data.extend(str(item) for item in data)

        elif isinstance(data, accepted_types):
            self.data.append(str(data))

        else:
            raise ValueError("Invalid data")


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, (int, float)) and not isinstance(item, bool) for item in data)
        return isinstance(data, (int, float)) and not isinstance(data, bool)

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        self._check_and_store(data, (int, float))


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, str) for item in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        self._check_and_store(data, (str,))


class LogProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        def valid_log(item: Any) -> bool:
            return (
                isinstance(item, dict)
                and all(
                    isinstance(k, str) and isinstance(v, str)
                    for k, v in item.items()
                )
            )

        if isinstance(data, list):
            return all(valid_log(item) for item in data)
        return valid_log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")

        if isinstance(data, dict):
            self.data.append(
                f"{data.get('log_level', '')}: {data.get('log_message', '')}"
            )
        else:
            for item in data:
                self.data.append(
                    f"{item.get('log_level', '')}: {item.get('log_message', '')}"
                )
