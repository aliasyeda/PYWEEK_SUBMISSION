from selenium import webdriver
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import time
import csv


options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--start-maximized")  # looks human-like

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

URL = "https://quotes.toscrape.com/js/"  
driver.get(URL)


time.sleep(3)


html = driver.page_source
soup = BeautifulSoup(html, "html.parser")


quotes = soup.find_all("div", class_="quote")

data = []
for q in quotes:
    text = q.find("span", class_="text").get_text(strip=True)
    author = q.find("small", class_="author").get_text(strip=True)
    data.append([text, author])


with open("quotes_dynamic.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Quote", "Author"])
    writer.writerows(data)

print("Dynamic scraping completed → quotes_dynamic.csv created")

driver.quit()
