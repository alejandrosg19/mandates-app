# flake8: noqa W503
# flake8: noqa E125
# pylint: disable=R0916
# type: ignore[arg-type]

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

        if _cluster is None or _schema is None:
            raise ValueError("Both 'cluster' and 'schema' must be provided")

        return MySQL(_cluster, _schema)


@dataclass
class Storage:
    """This class represents a Storage object"""

    mysql: MySQL

    @staticmethod
    def from_dict(obj: dict) -> "Storage":
        """Converts a dictionary to a Storage object"""
        _mysql = obj.get("mysql")
        if _mysql is None:
            raise ValueError("mysql must be provided")
        return Storage(MySQL.from_dict(_mysql))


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
        _url = str(obj.get("url")) if obj.get("url") else None
        _api_client = str(obj.get("api_client")) if obj.get("api_client") else None
        _user_name = str(obj.get("user_name")) if obj.get("user_name") else None
        _read_timeout = int(obj.get("read_timeout")) if obj.get("read_timeout") else None
        _retry_delay = int(obj.get("retry_delay")) if obj.get("retry_delay") else None
        _retry_count = int(obj.get("retry_count")) if obj.get("retry_count") else None

        return InsightService(
            _url, _api_client, _user_name, _read_timeout, _retry_delay, _retry_count
        )


@dataclass
class LLM:
    """This class represents a LLM configuration"""

    type: str
    model: str
    temperature: float
    top_p: float
    frequency_penalty: float
    presence_penalty: float
    max_tokens: int
    read_timeout: int

    @staticmethod
    def from_dict(obj: dict) -> "LLM":
        """Converts a dictionary to a LLM object"""

        _type = str(obj.get("type"))
        _model = str(obj.get("model"))
        _temperature = float(obj.get("temperature"))
        _top_p = float(obj.get("top_p"))
        _frequency_penalty = float(obj.get("frequency_penalty"))
        _presence_penalty = float(obj.get("presence_penalty"))
        _max_tokens = int(obj.get("max_tokens"))
        _read_timeout = int(obj.get("read_timeout", 60000))

        return LLM(_type, _model, _temperature, _top_p, _frequency_penalty, _presence_penalty, _max_tokens, _read_timeout)

@dataclass
class MandateFolder:
    """Represents the folder configurations for visa and mastercard. 
    Members must contain the folder ID in google drive."""

    visa: str
    mastercard: str
    analyse: str
    
    @staticmethod
    def from_dict(obj: dict) -> "MandateFolder":
        """Converts a dictionary to a MandateFolder"""
        _visa = obj.get("visa")
        _mastercard = obj.get("mastercard")
        _analyse = obj.get("analyse")

        return MandateFolder(_visa, _mastercard, _analyse)

@dataclass
class Configuration:
    """This class represents a Configuration object"""

    worker: Worker
    storage: Storage
    insight_service: InsightService
    llm: LLM
    mandate_folder: MandateFolder

    @staticmethod
    def from_dict(obj: dict) -> "Configuration":
        """Converts a dictionary to a Configuration object"""
        _worker = Worker.from_dict(obj.get("worker")) if obj.get("worker") else None
        _storage = Storage.from_dict(obj.get("storage")) if obj.get("storage") else None
        _insight_service = InsightService.from_dict(
            obj.get("insight_service")) if obj.get("insight_service") else None
        _llm = LLM.from_dict(obj.get("llm")) if obj.get("llm") else None
        _mandate_folder = MandateFolder.from_dict(obj.get("mandate_folder")) if obj.get("mandate_folder") else None

        if not _worker or not _storage or not _insight_service or not _llm or not _mandate_folder:
            raise ValueError("worker, storage and insight_service must be provided")

        return Configuration(_worker, _storage, _insight_service, _llm, _mandate_folder)


def load() -> Configuration:
    """Loads the configuration file and returns the configuration object"""
    config_reader = config.Config()
    configuration = json.loads(config_reader.read("configuration"))

    if configuration == "":
        raise ValueError("Configuration file is empty")

    app_config = Configuration.from_dict(configuration)
    return app_config
