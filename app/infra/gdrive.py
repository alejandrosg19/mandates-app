# type: ignore[misc]
# pylint: disable=W0703,E1131
"""Google drive upload functionality"""

import os
import time
from melitk import logging
from googleapiclient import discovery
from googleapiclient.http import MediaFileUpload


logger = logging.getLogger(__name__)


def _upload_file(
    drive_service: discovery.Resource,
    file_name: str,
    file_path: str,
    parent_id: str = None,
) -> None:
    """Upload a single file to Google Drive."""
    file_metadata = {"name": file_name}
    if parent_id:
        file_metadata["parents"] = [parent_id]  # type: ignore

    media = MediaFileUpload(file_path, resumable=True)
    drive_service.files().create(
        body=file_metadata, media_body=media, fields="id"
    ).execute()


def _create_folder(
    drive_service: discovery.Resource, folder_name: str, parent_id: str = None
) -> str:
    """Create a folder in Google Drive."""
    folder_metadata = {
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder",
    }
    if parent_id:
        folder_metadata["parents"] = [parent_id]  # type: ignore

    folder = drive_service.files().create(body=folder_metadata, fields="id").execute()
    return str(folder["id"])


def _upload_folder(
    drive_service: discovery.Resource, folder_path: str, parent_id: str = None
) -> str:
    folder_name = os.path.basename(folder_path)

    # Create the folder in Google Drive
    folder_id = _create_folder(drive_service, folder_name, parent_id)

    # Upload all files in the folder
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if os.path.isfile(item_path):
            _upload_file(drive_service, item, item_path, folder_id)
        elif os.path.isdir(item_path):
            upload_folder(drive_service, item_path, folder_id)

    return folder_id


def _find_folder_id_by_name(
    drive_service: discovery.Resource, folder_name: str
) -> (str | None):
    query = (
        f"mimeType = 'application/vnd.google-apps.folder' and name = '{folder_name}'"
    )
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    items = results.get("files", [])

    if items:
        print(f'Carpeta encontrada: {items[0]["name"]} con ID: {items[0]["id"]}')
        return str(items[0]["id"])

    return None


def upload_folder(
    drive_service: discovery.Resource, folder_path: str, parent_id: str = None
) -> str:
    """Recursively upload a folder to Google Drive. It retries 5 times if there is an error"""
    retry = 0
    max_retries = 5
    while True:
        try:
            created_folder_id = _upload_folder(drive_service, folder_path, parent_id)
            break
        except Exception as exception:
            logger.error(
                "an unexpected error has occurred while uploading to folder",
                extra={"tags": {"error", exception}},
            )
            # if an error occurrs, then delete prymary folder
            folder_name = os.path.basename(folder_path)
            folder_id = _find_folder_id_by_name(drive_service, folder_name)
            if folder_id:
                drive_service.files().delete(fileId=folder_id).execute()

            time.sleep(5)  # sleep 5 seconds before retry
            retry += 1
            if max_retries == retry:
                raise

    return created_folder_id
