# pylint: disable=E1136,R0913
"""Contains operations to download and upload MasterCard announcements
to a Google Drive folder"""

import datetime
from typing import List
from melitk import logging as meli_logging
from googleapiclient import discovery
from dateutil.relativedelta import relativedelta
from playwright.sync_api import (
    sync_playwright,
    APIRequestContext,
    BrowserContext,
    Page,
)
from app.infra import gdrive
from app.infra import playwright


logger = meli_logging.getLogger(__name__)


def _get_pdf_business_news_urls(
    request: APIRequestContext, from_date: datetime.date, to_date: datetime.date
) -> List[str]:
    """Gets all download urls. The date params are only to select the files in response, not to search for that date range,
    if a date range older than 6 months ago is provided, then it could return nothing because the response only contains current
    date minus 6 month old files. If a special month older is needed, then we must consider reimplement the behaviour
    """

    query_params = "view=vbn&sortOrder=-publishDate&limit=100&index=0&filter=publishdate:M1TO6%7C%7Cvbnregion:lac&vbnlanguage=en"
    url = f"https://secure.visaonline.com/gvol-gateway-api/search?{query_params}"
    files_to_process = request.get(url).json()
    downloads = []
    for file in files_to_process["data"]["results"]:
        publication_timestamp = (
            int(file["publishedDate"]) / 1000
        )  # divide b'cause datetime parsing need seconds not miliseconds
        publication_date = datetime.datetime.fromtimestamp(
            publication_timestamp
        ).date() + relativedelta(
            days=1
        )  # sum a day b'cause in frontend appears to sum a day.
        if from_date <= publication_date <= to_date:
            url = file["document"]["path"]
            downloads.append(f"https://secure.visaonline.com{url}")

    return downloads


def _login(browser: BrowserContext, user_name: str, password: str) -> Page:
    page: Page = browser.new_page()
    page.goto(
        "https://secure.visaonline.com/vbn?filter=publishdate:M1TO6%7C%7Cvbnregion:lac&limit=50"
    )
    page.fill('input[name="username"]', user_name)
    page.fill('input[name="password"]', password)
    page.press('input[name="password"]', "Enter")
    page.wait_for_selector('input[type="search"]')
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
    """Uploads Visa files to Google Drive. A valid username and password must be provided."""
    download_dir = f"/tmp/{folder_name}"  # nosec
    with sync_playwright() as sync_p:
        browser = playwright.get_context_browser(sync_p)
        logged_in_page = _login(browser, user_name, password)
        bundles = _get_pdf_business_news_urls(
            logged_in_page.request, from_date, to_date
        )
        logger.info("downloading files", extra={"tags": {"files": bundles}})
        playwright.download_files(browser, bundles, download_dir)
        logged_in_page.close()
        browser.close()

    logger.info("uploading to drive")
    # try upload 5 times
    created_folder_id = gdrive.upload_folder(
        drive_service, download_dir, parent_id=parent_folder_id
    )
    logger.info(
        "uploaded folder to drive", extra={"tags": {"folder_id": created_folder_id}}
    )
