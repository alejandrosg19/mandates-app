# type: ignore[misc]
# pylint: disable=E1136,R0913,W0703
"""Contains operations to download and upload MasterCard announcements
to a Google Drive folder"""

import shutil
import datetime
import json
import os
import zipfile
from typing import List
from melitk import logging as meli_logging
from googleapiclient import discovery
from playwright.sync_api import (
    sync_playwright,
    APIRequestContext,
    BrowserContext,
    Page,
    TimeoutError,
)
from app.infra import gdrive
from app.infra import playwright


logger = meli_logging.getLogger(__name__)


def _group_announcements_by_folder(downloaded_files: List[str]) -> None:
    for downloaded_file in downloaded_files:
        try:
            splitted_filepath = downloaded_file.split("/")
            file_name = splitted_filepath[-1]
            directory = "/".join(splitted_filepath[:-1]) + f"/{file_name.split('.')[0]}"
            if not os.path.exists(directory):
                os.mkdir(directory)
            else:
                logger.warning(f"Directory already exists: {directory}")
                continue

            if downloaded_file.endswith(".zip"):
                with zipfile.ZipFile(downloaded_file, "r") as zip_ref:
                    zip_ref.extractall(directory)

                os.remove(downloaded_file)
            elif downloaded_file.endswith(".pdf"):
                os.rename(downloaded_file, directory + "/" + file_name)
        except Exception as error:
            logger.error(
                "an unexpected error has occurred while grouping announcements by folder",
                extra={"tags": {"method": "_group_announcements_by_folder", "error": error}},
            )
            raise


def _get_announcements(
    request: APIRequestContext, from_date: datetime.date, to_date: datetime.date
) -> List[dict]:
    from_date_str = from_date.strftime("%Y-%m-%d")
    to_date_str = to_date.strftime("%Y-%m-%d")
    static_params = "fallback_to_enus=true&archived=excludeArchive&&date_filter.type=last_revised&labelkey=type_announce&"
    static_params += "labelkey=type_bulletin_announce&labelkey=ui_region_latinamerica_caribbean&labelkey=ui_region_all&"
    static_params += "page=1&rpp=20&sort.field=last_revised&sort.value=dec"
    variable_params = (
        f"date_filter.startValue={from_date_str}&date_filter.endValue={to_date_str}"
    )
    url = f"https://trc-be-prod.mastercard.com/api/bundlelist?{static_params}&{variable_params}"
    bundle_json_to_process = request.get(url).json()
    downloads = []
    while True:
        bundles = bundle_json_to_process["bundle_list"]
        for bundle in bundles:
            downloads.append(bundle)

        next_page = bundle_json_to_process["pagination_data"]["next_page"]
        if not next_page:
            break

        bundle_json_to_process = request.get(next_page).json()

    return downloads


def _download_file(browser: BrowserContext, url: str):
    # the next is a hack to download a file, if we open the download url it doesn't work
    html_content = f""" <html lang="en"> <body>
                <a id="download" href="{url}"> my_download_file </a>
                </body> </html> """

    page = browser.new_page()
    page.set_content(html_content)
    max_retries = 5
    retry = 0
    while True:
        try:
            with page.expect_download(timeout=5000) as download_info:
                page.click("#download")
                break
        except TimeoutError:
            raise
        except Exception as error:
            retry += 1
            if retry >= max_retries:
                raise

            logger.error(
                f"an unexpected error has occurred, retry #{retry} of #{max_retries}",
                extra={"tags": {"url": url, "error": error}},
            )

    page.close()
    return download_info


def _download_files(
    browser: BrowserContext, bundles: List[dict], download_dir: str
) -> List[str]:
    file_names = []
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)

    bundles_json_file_name = f"{download_dir}/bundles.json"
    with open(bundles_json_file_name, "w") as bundles_json_file:
        bundles_json_file.write(json.dumps(bundles, indent=4))
        file_names.append(bundles_json_file_name)

    errors = []

    for bundle in bundles:
        url = bundle["preprocessed_PDF"]
        logger.info("downloading file", extra={"tags": {"url": url}})
        try:
            download_info = _download_file(browser, url)
        except Exception as error:
            logger.warning(
                "could not download file", extra={"tags": {"url": url, "error": error}}
            )
            errors.append({"error": "could not download file", "file": bundle})
            continue

        download = download_info.value
        file_name = f"{download_dir}/{download.suggested_filename}"
        download.save_as(file_name)
        file_names.append(file_name)

    errors_file_name = f"{download_dir}/errors.json"
    with open(errors_file_name, "w") as errors_file:
        errors_file.write(json.dumps(errors, indent=4))
        file_names.append(errors_file_name)

    return file_names


def _login(browser: BrowserContext, user_name: str, password: str) -> Page:
    page: Page = browser.new_page()
    page.goto("https://www.mastercardconnect.com/-/sign-in", wait_until="networkidle")
    page.click("#onetrust-accept-btn-handler")
    page.click('text="Guardar"')
    page.fill('input[name="userId"]', user_name)
    page.fill('input[name="password"]', password)

    if page.locator('button[type="submit"]:has-text("Iniciar sesión")').count() > 0:
        logger.info("Iniciar sesión button find")
    else:
        logger.info("Iniciar sesión button not find")
    page.click('button[type="submit"]:has-text("Iniciar sesión")')

    if page.locator('button[type="button"]:has-text("Show me")').count() > 0:
        logger.info("Show me button find")
        page.click('button[type="button"]:has-text("Show me")')
    else:
        logger.info("Show me button not find")

    if page.locator('button[aria-label="Cerrar recorrido"]').count() > 0:
        logger.info("Cerrar recorrido button find")
        page.click('button[aria-label="Cerrar recorrido"]')
    else: 
        logger.info("Cerrar recorrido button not find")
    return page


def _navigate_to_announcements(page: Page) -> Page:
    selector = 'a[data-track-card-title="Technical Resource Center"]'
    page.wait_for_selector(selector)
    link_element = page.query_selector(selector)
    page.goto(link_element.get_attribute("href"))

    # wait for button "Accept Cookies" to be visible and click
    button_accept_cookies = "#onetrust-accept-btn-handler"
    page.wait_for_selector(button_accept_cookies)
    page.click(button_accept_cookies)
    return page


def upload_files(
    drive_service: discovery.Resource,
    user_name: str,
    password: str,
    folder_name: str,
    from_date: datetime.date,
    to_date: datetime.date,
    parent_folder_id: str = None,
) -> None:
    """Uploads MasterCard files to Google Drive. A valid username and password must be provided."""
    downloaded_files = []
    download_dir = f"/tmp/{folder_name}"

    if os.path.exists(download_dir):
        logger.info(f"Directory '{download_dir}' already exists. Replacing it.")
        shutil.rmtree(download_dir)
    os.makedirs(download_dir)

    with sync_playwright() as sync_p:
        browser = playwright.get_context_browser(sync_p)
        logged_in_page = _login(browser, user_name, password)
        page = _navigate_to_announcements(logged_in_page)
        bundles = _get_announcements(page.request, from_date, to_date)
        logger.info("downloading files")
        downloaded_files = _download_files(browser, bundles, download_dir)
        page.close()
        browser.close()

    logger.info("grouping files to folders")
    _group_announcements_by_folder(downloaded_files)
    logger.info("uploading to drive")

    created_folder_id = gdrive.upload_folder(
        drive_service, download_dir, parent_id=parent_folder_id
    )
    logger.info(
        "uploaded folder to drive", extra={"tags": {"folder_id": created_folder_id}}
    )