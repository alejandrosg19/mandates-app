"""This module is responsible for loading the
configuration file and returning the configuration object."""

import json
from dataclasses import dataclass

from melitk import config


@dataclass
class Worker:
    """This class represents a Worker object"""

    queue: str
    group: str

    @staticmethod
    def from_dict(obj: dict) -> "Worker":
        """Converts a dictionary to a Worker object"""
        _queue = str(obj.get("queue"))
        _group = str(obj.get("group"))
        return Worker(_queue, _group)


@dataclass
class MySQL:
    """This class represents a MySQL object"""

    cluster: str
    schema: str

    @staticmethod
    def from_dict(obj: dict) -> "MySQL":
        """Converts a dictionary to a MySQL object"""
        _cluster = obj.get("cluster")
        _schema = obj.get("schema")
        return MySQL(_cluster, _schema)


@dataclass
class Storage:
    """This class represents a Storage object"""

    mysql: MySQL

    @staticmethod
    def from_dict(obj: dict) -> "Storage":
        """Converts a dictionary to a Storage object"""
        _mysql = MySQL.from_dict(obj.get("mysql"))
        return Storage(_mysql)


@dataclass
class InsightService:
    """This class represents a InsightService object"""

    url: str
    api_client: str
    user_name: str
    read_timeout: int
    retry_delay: int
    retry_count: int

    @staticmethod
    def from_dict(obj: dict) -> "InsightService":
        """Converts a dictionary to a InsightService object"""
        _url = str(obj.get("url"))
        _api_client = str(obj.get("api_client"))
        _user_name = str(obj.get("user_name"))
        _read_timeout = int(obj.get("read_timeout"))
        _retry_delay = int(obj.get("retry_delay"))
        _retry_count = int(obj.get("retry_count"))
        return InsightService(
            _url, _api_client, _user_name, _read_timeout, _retry_delay, _retry_count
        )


@dataclass
class Configuration:
    """This class represents a Configuration object"""

    worker: Worker
    storage: Storage
    insight_service: InsightService

    @staticmethod
    def from_dict(obj: dict) -> "Configuration":
        """Converts a dictionary to a Configuration object"""
        _worker = Worker.from_dict(obj.get("worker"))
        _storage = Storage.from_dict(obj.get("storage"))
        _insight_service = InsightService.from_dict(obj.get("insight_service"))
        return Configuration(_worker, _storage, _insight_service)


def load() -> Configuration:
    """Loads the configuration file and returns the configuration object"""
    config_reader = config.Config()
    configuration = json.loads(config_reader.read("configuration"))
    app_config = Configuration.from_dict(configuration)
    return app_config
