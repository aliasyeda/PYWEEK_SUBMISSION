import requests
from bs4 import BeautifulSoup
import csv
import time



URL = "https://quotes.toscrape.com/"

headers = {
    "User-Agent": "Mozilla/5.0"
}


response = requests.get(URL, headers=headers)

if response.status_code != 200:
    print("Failed to fetch the page")
    exit()


soup = BeautifulSoup(response.text, "html.parser")


quotes = soup.find_all("div", class_="quote")

data = []
for q in quotes:
    text = q.find("span", class_="text").get_text(strip=True)
    author = q.find("small", class_="author").get_text(strip=True)

    data.append([text, author])

with open("quotes_static.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Quote", "Author"])
    writer.writerows(data)

print("Static scraping done → quotes_static.csv created successfully")
