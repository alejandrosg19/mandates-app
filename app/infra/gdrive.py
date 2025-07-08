# type: ignore[misc]
# pylint: disable=W0703,E1131
"""Google drive functionality for file operations"""

import os
import time
from melitk import logging
from googleapiclient import discovery
from typing import List, Dict, Optional
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload


logger = logging.getLogger(__name__)


def upload_file(
    drive_service: discovery.Resource,
    file_name: str,
    file_path: str,
    parent_id: str = None,
    shareable_link: bool = False,
) -> None:
    """Upload a single file to Google Drive."""
    file_metadata = {"name": file_name}
    if parent_id:
        file_metadata["parents"] = [parent_id]
    media = MediaFileUpload(file_path, resumable=True)
    logger.info(
        "Uploading file to Google Drive",
        extra={"tags": {"file_name": file_name, "parent_id": parent_id}},
    )
    try:
        file = drive_service.files().create(
            body=file_metadata, media_body=media, fields="id"
        ).execute()
        file_id = file.get("id")
        logger.info(
            "File uploaded successfully",
            extra={"tags": {"file_name": file_name, "parent_id": parent_id}},
        )
        if shareable_link:
            drive_service.permissions().create(
                fileId=file_id,
                body={"type": "anyone", "role": "reader"},
            ).execute()

            file_info = drive_service.files().get(
                fileId=file_id, fields="webViewLink"
            ).execute()
            return file_info.get("webViewLink")
        return None
    except HttpError as e:
        logger.error(
            "Error uploading file to Google Drive",
            extra={"tags": {"file_name": file_name, "error": str(e)}},
        )
        raise
    except Exception as e:
        logger.error(
            "Unexpected error while uploading file",
            extra={"tags": {"file_name": file_name, "error": str(e)}},
        )
        raise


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

    logger.info(
        "Creating folder in Google Drive",
        extra={"tags": {"folder_name": folder_name, "parent_id": parent_id}},
    )
    try:
        folder = drive_service.files().create(body=folder_metadata, fields="id").execute()
        logger.info(
            "Folder created successfully",
            extra={"tags": {"folder_name": folder_name, "folder_id": folder['id']}},
        )
        return str(folder["id"])
    except HttpError as e:
        logger.error(
            "Error creating folder in Google Drive",
            extra={"tags": {"folder_name": folder_name, "error": str(e)}},
        )
        raise
    except Exception as e:
        logger.error(
            "Unexpected error while creating folder",
            extra={"tags": {"folder_name": folder_name, "error": str(e)}},
        )
        raise


def _upload_folder(
    drive_service: discovery.Resource, folder_path: str, parent_id: str = None
) -> str:
    folder_name = os.path.basename(folder_path)

    logger.info(
        "Uploading folder to Google Drive",
        extra={"tags": {"folder_name": folder_name, "parent_id": parent_id}},
    )
    try:
        # Create the folder in Google Drive
        folder_id = _create_folder(drive_service, folder_name, parent_id)

        if folder_id:
            logger.info(
                "Folder already exists in Google Drive",
                extra={"tags": {"folder_name": folder_name, "folder_id": folder_id}},
            )
        else:
            logger.info(
                "Creating folder in Google Drive",
                extra={"tags": {"folder_name": folder_name, "parent_id": parent_id}},
            )
            folder_id = _create_folder(drive_service, folder_name, parent_id)

        # Upload all files in the folder
        for item in os.listdir(folder_path):
            item_path = os.path.join(folder_path, item)
            if os.path.isfile(item_path):
                upload_file(drive_service, item, item_path, folder_id)
            elif os.path.isdir(item_path):
                _upload_folder(drive_service, item_path, folder_id)

        logger.info(
            "Folder uploaded successfully",
            extra={"tags": {"folder_name": folder_name, "folder_id": folder_id}},
        )
        return folder_id
    except Exception as e:
        logger.error(
            "Unexpected error while uploading folder",
            extra={"tags": {"folder_name": folder_name, "error": str(e)}},
        )
        raise



    query = (
        f"mimeType = 'application/vnd.google-apps.folder' and name = '{folder_name}'"
    )
    logger.info(
        "Searching for folder by name in Google Drive",
        extra={"tags": {"folder_name": folder_name}},
    )
    try:
        results = drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get("files", [])

        if items:
            logger.info(
                "Folder found in Google Drive",
                extra={"tags": {"folder_name": folder_name, "folder_id": items[0]['id']}},
            )
            return str(items[0]["id"])

        logger.info(
            "Folder not found in Google Drive",
            extra={"tags": {"folder_name": folder_name}},
        )
        return None
    except HttpError as e:
        logger.error(
            "Error searching for folder in Google Drive", extra={"tags": {"error": str(e)}}
        )
        raise
    except Exception as e:
        logger.error(
            "Unexpected error while searching for folder",
            extra={"tags": {"folder_name": folder_name, "error": str(e)}},
        )
        raise


def upload_folder(
    drive_service: discovery.Resource, folder_path: str, parent_id: str = None
) -> str:
    """Recursively upload a folder to Google Drive. It retries 5 times if there is an error"""
    retry = 0
    max_retries = 5
    retry_delay = 5
    while True:
        try:
            created_folder_id = _upload_folder(drive_service, folder_path, parent_id)
            break
        except Exception as error:
            time.sleep(retry_delay)
            if retry == max_retries - 1:
                logger.error(f"Error uploading folder {folder_path}: {error}")
                raise error

            time.sleep(5)
            retry += 1
            if max_retries == retry:
                raise

    return created_folder_id


def find_folder_by_name(
    drive_service: discovery.Resource, 
    folder_name: str, 
    parent_id: str = None
) -> Optional[str]:
    """Find a folder by name within a parent folder.
    
    Args:
        drive_service: Google Drive service instance
        folder_name: Name of the folder to find
        parent_id: ID of the parent folder. If None, searches in all folders
        
    Returns:
        The ID of the found folder or None if not found
    """
    if parent_id:
        query = f"name = '{folder_name}' and '{parent_id}' in parents and "\
               f"mimeType = 'application/vnd.google-apps.folder' and trashed=false"
    else:
        query = f"name = '{folder_name}' and "\
               f"mimeType = 'application/vnd.google-apps.folder' and trashed=false"
        
    try:
        results = drive_service.files().list(q=query, fields="files(id, name)").execute()
        folders = results.get('files', [])
        
        if not folders:
            logger.warning(f"Folder '{folder_name}' not found")
            return None
        
        return folders[0]['id']
    except Exception as e:
        logger.error(f"Error finding folder by name: {str(e)}")
        return None


def get_files_in_folder(
    drive_service: discovery.Resource,
    folder_id: str,
    file_type: str = None
) -> List[Dict]:
    """Get files within a folder.
    
    Args:
        drive_service: Google Drive service instance
        folder_id: ID of the folder to list files from
        file_type: Optional MIME type filter
        
    Returns:
        List of file metadata objects
    """
    query = f"'{folder_id}' in parents and trashed=false"
    
    if file_type:
        query += f" and mimeType = '{file_type}'"
        
    try:
        results = drive_service.files().list(q=query, fields="files(id, name)").execute()
        return results.get('files', [])
    except Exception as e:
        logger.error(f"Error listing files in folder: {str(e)}")
        return []