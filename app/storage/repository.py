"""This module contains the abstract class that represents the repository."""

import typing
from abc import ABC, abstractmethod


class RepositoryError(Exception):
    """Represents a general purpose error when a data could not be fetched from
    the repository."""


class NotFoundError(RepositoryError):
    """Represents an error when an item doesn't exist into the repository."""


class Mandates(ABC):
    """This abstract class represents the repository. It contains the methods
    that should be implemented by the concrete repository classes."""

    @abstractmethod
    def get(self, key: str) -> typing.Any:
        """Gets an item from the repository."""

    @abstractmethod
    def save(self, item: typing.Any) -> None:
        """Saves an item into the repository."""

    @abstractmethod
    def update(self, item: typing.Any) -> None:
        """Updates an item into the repository."""

    @abstractmethod
    def bulk_get(self, keys: typing.Any) -> typing.Any:
        """Gets items from the repository."""
