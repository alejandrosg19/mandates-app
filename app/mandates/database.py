"""Database helper functions"""
from melitk.kvsclient import KVSDataBase, Item
from os import environ
from melitk.kvsclient.exceptions import KeyNotFoundError
import os
import json

def get_database_client():
    application = environ.get("APPLICATION", "local")
    if application == 'local':
        return InFileDatabase()
    else:
        return KVSDataBase(config={"KVS_CONTAINER_NAME": "mandates-db-stg"})

def add_to_lastest_generations(dbClient, task_id):
    latest_tasks = dbClient.get('latest_tasks')
    latest_tasks.value.append(task_id)

    if len(latest_tasks.value) > 0:
        latest_tasks.value = latest_tasks.value[-10:]

    dbClient.update('latest_tasks', latest_tasks)

def get_latest_generations(dbClient):
    latest_tasks = dbClient.get('latest_tasks')
    dbClient.bulk_get(latest_tasks.value)

class InFileDatabase:
    """Database for local development"""

    def __init__(self) -> None:
        self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(self.data_dir, exist_ok=True)

    def _get_file_path(self, key):
        return os.path.join(self.data_dir, f"{key}.json")

    def get(self, key):
        file_path = self._get_file_path(key)
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                data = json.load(f)
            return Item(key, data)
        else:
            raise KeyNotFoundError(f"key not found: {key}")

    def put(self, item):
        file_path = self._get_file_path(item.key)
        with open(file_path, 'w') as f:
            json.dump(item.value, f)

    def update(self, item):
        self.put(item)
