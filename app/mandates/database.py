# type: ignore[attr-defined]
# type: ignore[no-any-return]

"""Database helper functions"""

import typing
from os import environ

from melitk.kvsclient import Item, KVSDataBase
from melitk.kvsclient.exceptions import KeyNotFoundError

from app.storage.infile import mandates


def get_database_client() -> typing.Any:
    """Get the database client based on the environment variable APPLICATION"""
    application = environ.get("APPLICATION", "local")
    if application == "local":
        return mandates.MandatesRepository()
    return KVSDataBase(config={"KVS_CONTAINER_NAME": "mandates-db"})


def add_to_lastest_analysis(db_client: typing.Any, task_id: str) -> None:
    """Add the task_id to the latest analysis list"""
    key = "latest_tasks"
    try:
        latest_tasks = db_client.get(key)
    except KeyNotFoundError:
        latest_tasks = Item(key, [])
        db_client.save(latest_tasks)

    latest_tasks.value.append(task_id)

    if len(latest_tasks.value) > 0:
        latest_tasks.value = latest_tasks.value[-10:]

    db_client.update(latest_tasks)


def get_latest_analysis(db_client: typing.Any) -> typing.List[typing.Any]:
    """Get the latest analysis"""
    latest_tasks = db_client.get("latest_tasks")
    result = db_client.bulk_get(latest_tasks.value)

    values = [x.value for x in result.ok]

    sorted_values = sorted(values, key=lambda x: x["queued_at"], reverse=True)
    return sorted_values
