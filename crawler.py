import sys
from time import sleep

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

TIMEOUT = 5
URL = "https://ci.android.com/builds/branches/aosp-llvm-toolchain/grid?legacy=1"


def main():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(
        options=options
    )

    print("Stage 1", file=sys.stderr)
    # Stage 1: Find build
    driver.get(URL)
    grid_page_app = WebDriverWait(driver, TIMEOUT).until(EC.presence_of_element_located((By.TAG_NAME, "grid-page-app"))).shadow_root
    # FIXME: wait for specific shadow root to be displayed
    sleep(TIMEOUT)

    build_grid = grid_page_app.find_element(By.CSS_SELECTOR, "build-grid").shadow_root
    href = build_grid.find_element(By.CSS_SELECTOR, "a[href*='/llvm_linux/latest']").get_attribute("href")
    build_id = href.split("/")[-3]
    print(build_id)

    print("Stage 2", file=sys.stderr)
    # Stage 2: Get artifact
    driver.get(href)
    artifact_page_app = WebDriverWait(driver, TIMEOUT).until(EC.presence_of_element_located((By.TAG_NAME, "artifact-page-app"))).shadow_root
    sleep(TIMEOUT)
    artifact_list = artifact_page_app.find_element(By.CSS_SELECTOR, "artifact-list").shadow_root
    artifacts = artifact_list.find_elements(By.CSS_SELECTOR, "artifact-folder")
    for artifact in artifacts:
        try:
            href = artifact.shadow_root.find_element(By.CSS_SELECTOR, f"a[href*='clang-{build_id}']").get_attribute("href")
            break
        except NoSuchElementException:
            continue

    if href is None:
        print("Failed to find prebuilt clang!", file=sys.stderr)
        exit(1)

    print("Stage 3", file=sys.stderr)
    # Stage 3: Download artifact
    driver.get(href)
    artifact_viewer_app = WebDriverWait(driver, TIMEOUT).until(EC.presence_of_element_located((By.TAG_NAME, "artifact-viewer-app"))).shadow_root
    sleep(TIMEOUT)
    artifact_viewer = artifact_viewer_app.find_element(By.CSS_SELECTOR, "artifact-viewer").shadow_root
    href = artifact_viewer.find_element(By.CSS_SELECTOR, "a[href^='https://storage.googleapis.com'").get_attribute("href")

    print(href)
    driver.quit()


if __name__ == "__main__":
    main()
