#!/bin/python
import argparse
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlunparse
import os

def get(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0" } #"arachnida42"}
    return requests.get(url=url, headers = headers)

def fetch_img(src, url, out_path):
    full_url = urljoin(url, src)
    filename = os.path.basename(urlparse(full_url).path)
    full_path = os.path.join(out_path, filename)
    if os.path.exists(full_path):
        return
    img = get(full_url)
    if img.status_code != 200:
        return
    with open(full_path, "wb") as f:
        f.write(img.content)
    print(f"Saved: {full_path}")

def scrap(url, max_depth, out_path):
    if max_depth <= 0 or url == None:
        return
    r = get(url)
    if r.status_code >= 400:
        print("HTTP error: " + url)
        return
    soup = BeautifulSoup(r.text, 'html.parser')
    img = soup.find_all('img')
    for i in img:
        fetch_img(i.get('src'), url, out_path)
    link = soup.find_all('a')
    for a in link:
        href = (a.get('href') or '').strip()
        if not href:
            continue
        p = urlparse(href)
        if p.scheme and p.scheme not in ('http', 'https'):
            continue
        if p.netloc:
            full_url = href if p.scheme else f"{urlparse(url).scheme}:{href}"
        else:
            full_url = urljoin(url, href)
        scrap(full_url, max_depth - 1, out_path)

def main():
    parser = argparse.ArgumentParser(prog='arachnida')
    parser.add_argument("-r", "--recursive", help="Recursively downloads the images in a URL received as a parameter.", action="store_true")
    parser.add_argument("-l", "--depth", help="indicates the maximum depth level of the recursive download. If not indicated, it will be 5", type=int, default=5)
    parser.add_argument("-p", "--path", help="Indicates the path where the downloaded files will be saved. If not specified, ./data/ will be used.", default="data/")
    parser.add_argument("url")
    args = parser.parse_args()

    recursive = args.recursive
    max_depth = args.depth if recursive else 1
    out_path = args.path
    if not args.url:
        print("You ust provide an URL")
        return
    else:
        url = args.url
    os.makedirs(out_path, exist_ok=True)
    scrap(url, max_depth, out_path)

if __name__ == '__main__':
    main()
