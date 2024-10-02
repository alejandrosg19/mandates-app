"""Database helper functions"""

from melitk.kvsclient import KVSDataBase, Item
from os import environ
from melitk.kvsclient.exceptions import KeyNotFoundError
from app.storage.infile import mandates


def get_database_client():
    application = environ.get("APPLICATION", "local")
    if application == "local":
        return mandates.MandatesRepository()
    return KVSDataBase(config={"KVS_CONTAINER_NAME": "mandates-db"})


def add_to_lastest_generations(dbClient, task_id):
    key = "latest_tasks"
    try:
        latest_tasks = dbClient.get(key)
    except KeyNotFoundError:
        latest_tasks = Item(key, [])
        dbClient.save(latest_tasks)

    latest_tasks.value.append(task_id)

    if len(latest_tasks.value) > 0:
        latest_tasks.value = latest_tasks.value[-10:]

    dbClient.update(latest_tasks)


def get_latest_generations(dbClient):
    latest_tasks = dbClient.get("latest_tasks")
    result = dbClient.bulk_get(latest_tasks.value)

    values = [x.value for x in result.ok]

    sorted_values = sorted(values, key=lambda x: x["queued_at"], reverse=True)
    return sorted_values
