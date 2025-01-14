"""Playwright utilities"""
import os
from typing import List
from playwright.sync_api import (
    BrowserContext,
    PlaywrightContextManager,
)


def get_context_browser(playwright: PlaywrightContextManager) -> BrowserContext:
    """Obtains a new BrowserContext to navigate in headless mode"""
    executable = "/usr/bin/chromium"
    locale = "es-ES"
    args = ["--database"]
    browser = playwright.chromium.launch(
        executable_path=executable, args=args
    ).new_context(locale=locale, accept_downloads=True)
    return browser


def download_files(
    browser: BrowserContext, urls: List[str], download_dir: str
) -> List[str]:
    """downloads the given list of url files to the specified download_dir"""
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
