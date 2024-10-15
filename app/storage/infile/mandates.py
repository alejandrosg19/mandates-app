# type: ignore[attr-defined]
# type: ignore[no-untyped-def]

"""This module contains the MandatesRepository class for a local development database."""

import json
import os
import typing

from melitk.kvsclient import Item
from melitk.kvsclient.exceptions import KeyNotFoundError
from melitk.kvsclient.item.item import ItemsCollection
from typing_extensions import override

from app.storage import repository


class MandatesRepository(repository.Mandates):
    """Database for local development"""

    def __init__(self) -> None:
        self.data_dir = os.path.join(os.path.dirname(__file__), "data")
        os.makedirs(self.data_dir, exist_ok=True)

    def _get_file_path(self, key: str) -> str:
        return os.path.join(self.data_dir, f"{key}.json")

    @override
    def get(self, key: str) -> Item:
        file_path = self._get_file_path(key)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
            return Item(key, data)
        raise KeyNotFoundError(f"key not found: {key}")

    @override
    def save(self, item: typing.Any) -> None:
        file_path = self._get_file_path(item.key)
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(item.value, file)

    @override
    def update(self, item: typing.Any) -> None:
        self.save(item)

    @override
    def bulk_get(self, keys: typing.Any) -> ItemsCollection:
        collection = ItemsCollection()
        for key in keys:
            try:
                item = self.get(key)
                collection.ok.append(item)
            except KeyNotFoundError:
                collection.not_found.append(key)
        return collection
