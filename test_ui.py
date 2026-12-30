from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":390,"height":146})
    page.set_content("""<body style="background:#101828"><div><section>
    <a class="stream-abcde">Exemplo 4K PT-BR</a>
    <a class="stream-abcde">Exemplo 1080p ENG</a>
    <a class="stream-abcde">Outra 4K PT-BR</a>
    </section></div></body>""")
    page.add_script_tag(path=sys.argv[1] if len(sys.argv)>1 else 'filters.js')
    page.locator("sf-bar input").fill("exemplo")
    q,a=page.locator("sf-bar select").all()
    q.select_option("4K")
    a.select_option("Português BR")
    assert page.locator("a:visible").count()==1
    page.locator("sf-bar").screenshot(path="preview.png")
    page.locator("sf-bar button").click()
    assert page.locator("a:visible").count()==3
    print("Filters passed")
