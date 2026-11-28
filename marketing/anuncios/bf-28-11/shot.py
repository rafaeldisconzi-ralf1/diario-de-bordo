import pathlib
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent.resolve(); out=here/'imagens'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
    pg=b.new_page(viewport={'width':1080,'height':1920})
    for n,k in [('img2','papel'),('img3','toque'),('img6','depo')]:
        pg.goto((here/'src-fds'/'foto.html').as_uri()+f'?id={k}&f=916'); pg.wait_for_timeout(800)
        pg.screenshot(path=str(out/f'{n}-{k}-bf-9x16.jpg'),type='jpeg',quality=92)
    pg.goto((here/'src-pack'/'foto.html').as_uri()+'?id=depo2&f=916'); pg.wait_for_timeout(800)
    pg.screenshot(path=str(out/'n3-depo2-bf-9x16.jpg'),type='jpeg',quality=92)
    for n,k in [('ia1','fala'),('ia2','frete'),('ia3','sobrou')]:
        pg.goto((here/'src-pack'/'ia.html').as_uri()+f'?id={k}&f=916'); pg.wait_for_timeout(900)
        pg.screenshot(path=str(out/f'{n}-{k}-bf-9x16.jpg'),type='jpeg',quality=92)
    b.close()
