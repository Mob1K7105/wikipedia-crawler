import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from collections import deque
import os
from urllib.parse import quote

print("Working directory:", os.getcwd())

base = 'https://en.wikipedia.org/wiki/'

class Links:
    def __init__(self):
        self.all = set()
        self.wikipedia = set()

    def add(self, link, base_url):
        if not link:
            return

        full_link = urljoin(base_url, link)

        self.all.add(full_link)

        if full_link.startswith("https://en.wikipedia.org/wiki/"):
            self.wikipedia.add(full_link)



def all_links():
    for link in soup.find_all("a"):
        print(link)

def text2url(text):
    text = text.strip()
    text = text.replace(' ', '_')
    text = quote(text, safe="_()")

    return base + text

def url2text(url):
    raw_text = url.split("/wiki/")[-1]
    text = raw_text.replace('_', ' ')
    return text


def validfile(link, title, base):
    if not link:
        return False

    if "/wiki/" not in link:
        return False

    article = link.split("/wiki/")[-1]
    pretext = link.split("/wiki")[0]
    pretext_base = base.split("/wiki")[0]

    if pretext != pretext_base:
        return False

    if ":" in article or "#" in article:
        return False

    #links
    invalids  = ['ISBN_(identifier)', 'Doi_(identifier)', 'PMC_(identifier)', 
    'PMID_(identifier)', 'Bibcode_(identifier)', 'Main_Page']
    
    #titles
    invalids_titles = ['Edit this at Wikidata','PDF', 'Visit the main page [z]']

    invalid_identifier: bool = False

    for invalid in invalids: 
        if invalid in link:
            invalid_identifier = True

    for invalids_title in invalids_titles:
        if title and invalids_title in title:
            invalid_identifier = True

    if invalid_identifier:
        return False

    return True


def temporary():

    for heading in soup.find_all(["h1", "h2", "h3"]):
        headings.append(heading.get_text(strip=True))
    
    print(f'Found {len(headings)} headings and  {len(links)} links')
    
    for heading in headings:
        print(heading)
    
def write_file(title, href):
    #print("Writing:", title, href)

    with open("myfile.txt", "a") as f:
        f.write(f"{title} | {href}\n")

def file_collector(soup, url):
    links = Links()

    get_links(url)

def open_url(url):

    headers = {
        "User-Agent": "MobWebCrawler/0.1 (learning project; contact: your-email@example.com)"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

    except requests.exceptions.Timeout:
        print("Timed out:", url)
        return None

    except requests.exceptions.RequestException as error:
        print("Request failed:", url, error)
        return None

    return BeautifulSoup(response.text, "html.parser")

def get_links(main_link):
    soup = open_url(main_link)
    if soup is None:
        return []

    collection = []

    for link in soup.find_all('a'):
        href = link.get('href')
        title = link.get('title')

        if not href:
            continue

        full_link = urljoin(main_link, href)

        if validfile(full_link, title, main_link):
            collection.append((title, full_link))

            #if title:
              #  print(f"{title} | {full_link}")
               # write_file(title, href)
    print("Found", len(collection), "valid links")

    return collection

def depth(url, destination):
    start = url

    queue = deque()
    checked = {start}
    queue.append(start)

    parent = {}

    pages_checked = 0

    while queue:
        current = queue.popleft()
        print("Checking:", current)
        pages_checked += 1

        print(
        "Checking page:",
        pages_checked,
        "| queue size:",
        len(queue),
        "| checked:",
        len(checked)
         )   

        links = get_links(current)

        for title, next_url in links:
            if next_url not in checked and validfile(next_url, title, start):
                checked.add(next_url)
                queue.append(next_url)

                parent[next_url] = current

                if next_url == destination:
                    print('Found!')
                    
                    path = []
                    current = destination
                    while current != start:
                        path.append(url2text(current))
                        current = parent[current]
                    
                    path.append(url2text(start))
                    path.reverse()
                    return path
                    

    

def main():

    url = text2url(input("Start: "))

    destination = text2url(input('Destination: '))

    headers = {
        "User-Agent": "MobWebCrawler/0.1 (learning project; contact: your-email@example.com)"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    print("Status:", response.status_code)

    soup = BeautifulSoup(response.text, "html.parser")

    print(depth(url, destination))

main()