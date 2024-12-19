# pylint: disable=E1136,R0913
"""Contains operations to download and upload MasterCard announcements
to a Google Drive folder"""

import datetime
import os
import zipfile
from typing import List
from melitk import logging as meli_logging
from googleapiclient import discovery
from googleapiclient.http import MediaFileUpload
from playwright.sync_api import (
    sync_playwright,
    APIRequestContext,
    BrowserContext,
    Page,
)


logger = meli_logging.getLogger(__name__)


def _group_announcements_by_folder(downloaded_files: List[str]) -> None:
    for downloaded_file in downloaded_files:
        splitted_filepath = downloaded_file.split("/")
        file_name = splitted_filepath[-1]
        directory = "/".join(splitted_filepath[:-1]) + "/" + file_name.split(".")[0]
        if downloaded_file.endswith(".zip"):
            with zipfile.ZipFile(downloaded_file, "r") as zip_ref:
                zip_ref.extractall(directory)

            os.remove(downloaded_file)
        else:
            os.mkdir(directory)
            os.rename(downloaded_file, directory + "/" + file_name)


def _get_announcements_urls(request: APIRequestContext, from_date: datetime.date, to_date: datetime.date) -> List[str]:
    from_date_str = from_date.strftime("%Y-%m-%d")
    to_date_str = to_date.strftime("%Y-%m-%d")
    static_params = "fallback_to_enus=true&archived=excludeArchive&&date_filter.type=last_revised&labelkey=type_announce&"
    static_params += "labelkey=type_bulletin_announce&page=1&rpp=20&sort.field=last_revised&sort.value=dec"
    variable_params = f"date_filter.startValue={from_date_str}&date_filter.endValue={to_date_str}"
    url = f"https://trc-be-prod.mastercard.com/api/bundlelist?{static_params}&{variable_params}"
    bundle_json_to_process = request.get(url).json()
    downloads = []
    while True:
        bundles = bundle_json_to_process["bundle_list"]
        for bundle in bundles:
            pdf = bundle["preprocessed_PDF"]
            downloads.append(pdf)

        next_page = bundle_json_to_process["pagination_data"]["next_page"]
        if not next_page:
            break

        bundle_json_to_process = request.get(next_page).json()

    return downloads


def _download_files(
    browser: BrowserContext, urls: List[str], download_dir: str
) -> List[str]:
    file_names = []
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)

    for url in urls:
        # the next is a hack to download a file, if we open the download url it doesn't work
        html_content = f""" <html lang="en"> <body>
                    <a id="download" href="{url}"> my_download_file </a>
                    </body> </html> """

        page = browser.new_page()
        page.set_content(html_content)
        with page.expect_download() as download_info:
            page.click("#download")

        download = download_info.value
        file_name = f"{download_dir}/{download.suggested_filename}"
        download.save_as(file_name)
        file_names.append(file_name)

    return file_names


def _login(browser: BrowserContext, user_name: str, password: str) -> Page:
    page: Page = browser.new_page()
    page.goto("https://www.mastercardconnect.com/-/sign-in", wait_until="networkidle")
    page.click("#onetrust-accept-btn-handler")
    page.click('text="Guardar"')
    page.fill('input[name="userId"]', user_name)
    page.fill('input[name="password"]', password)
    page.click('button[type="submit"]:has-text("Iniciar sesión")')
    page.click('button[type="button"]:has-text("Show me")')
    page.click('button[aria-label="Cerrar recorrido"]')
    return page


def _navigate_to_announcements(page: Page) -> Page:
    selector = 'a[data-track-card-title="Technical Resource Center"]'
    page.wait_for_selector(selector)
    link_element = page.query_selector(selector)
    page.goto(link_element.get_attribute("href"))
    page.click('text="Accept Cookies"')
    return page


def _upload_file(
    drive_service: discovery.Resource, file_name: str, file_path: str, parent_id: str=None
) -> None:
    """Upload a single file to Google Drive."""
    file_metadata = {"name": file_name}
    if parent_id:
        file_metadata["parents"] = [parent_id]  # type: ignore

    media = MediaFileUpload(file_path, resumable=True)
    drive_service.files().create(body=file_metadata, media_body=media, fields="id").execute()


def _create_folder(
    drive_service: discovery.Resource, folder_name: str, parent_id: str=None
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
    drive_service: discovery.Resource, folder_path: str, parent_id: str=None
) -> None:
    """Recursively upload a folder to Google Drive."""
    folder_name = os.path.basename(folder_path)

    # Create the folder in Google Drive
    folder_id = _create_folder(drive_service, folder_name, parent_id)

    # Upload all files in the folder
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if os.path.isfile(item_path):
            _upload_file(drive_service, item, item_path, folder_id)
        elif os.path.isdir(item_path):
            _upload_folder(drive_service, item_path, folder_id)


def upload_files(
    drive_service: discovery.Resource,
    user_name: str, password: str,
    folder_name: str,
    from_date: datetime.date, to_date: datetime.date,
    parent_folder_id: str=None,
) -> None:
    """Uploads MasterCard files to Google Drive. A valid username and password must be provided."""
    downloaded_files = []
    download_dir = f"/tmp/{folder_name}"  # nosec
    with sync_playwright() as playwright:
        executable = "/usr/bin/chromium"
        browser: BrowserContext = playwright.chromium.launch(executable_path=executable, args=["--database"]).new_context(
            locale="es-ES", accept_downloads=True
        )
        logged_in_page = _login(browser, user_name, password)
        page = _navigate_to_announcements(logged_in_page)
        bundles = _get_announcements_urls(page.request, from_date, to_date)
        logger.info("downloading files", extra={"tags": {"files": bundles}})
        downloaded_files = _download_files(browser, bundles, download_dir)
        page.close()
        browser.close()

    logger.info("grouping files to folders")
    _group_announcements_by_folder(downloaded_files)
    logger.info("uploading to drive")
    _upload_folder(drive_service, download_dir, parent_id=parent_folder_id)
