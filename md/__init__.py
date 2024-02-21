from aiofiles import open
from bs4 import BeautifulSoup
from markdown import markdown
from pathlib import Path
from urllib.parse import quote


async def read_markdown(path: Path):
    async with open(path, "r", encoding="utf-8") as f:
        content = await f.read()
        return markdown(content)


async def get_markdown_title(path: Path):
    async with open(path, "r", encoding="utf-8") as f:
        for line in await f.readlines():
            if line.startswith("# "):
                return line[2:].strip()
    return ""


async def with_content(html: str):
    soup = BeautifulSoup(html, "html.parser")
    result = html
    content = "<ol>"
    for title in soup.select("h2"):
        text = title.text
        href = quote(text)
        result = result.replace(str(title), f"<h2 id='{href}'>{text}</h2>")
        content += f"<li><a href='#{href}'>{text}</a></li>"
    content += "</ol>"

    title = str(soup.select_one("h1"))
    result = result.replace(title, title + content)
    return result
