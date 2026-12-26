from playwright.sync_api import sync_playwright
from pathlib import Path
import os
root=Path(__file__).parent
base='http://127.0.0.1:8458/'
routes={'/':'O futuro dos aromas.','/projeto':'A origem de uma ideia.','/pesquisa':'Pesquisa começa pela pergunta.','/conceito':'Conceito, não produto.','/aplicacoes':'Três contextos, recortes distintos.','/aplicacoes/ambientes':'Ambientes.','/aplicacoes/alimentos':'Alimentos.','/aplicacoes/fragrancias':'Fragrâncias.','/comparar':'Caderno de comparação.','/mercado':'Mercado como hipótese.','/desafios':'O que permanece em aberto.','/glossario':'Vocabulário do dossiê.','/sobre':'Sobre o MicroArome.','/investimento':'Uma pesquisa em perspectiva.','/inexistente':'Fora do dossiê.'}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/tmp/chromium'),args=['--no-sandbox'])
 errors=[]
 for width in (1440,768,375):
  page=browser.new_page(viewport={'width':width,'height':900},device_scale_factor=1)
  page.on('pageerror',lambda e:errors.append(str(e)))
  for route,title in routes.items():
   page.goto(base+'#'+route)
   page.get_by_role('heading',level=1,name=title,exact=True).wait_for()
   assert page.locator('h1').count()==1,(width,route)
   assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),(width,route,page.evaluate('document.documentElement.scrollWidth'))
   name={'/':'home','/pesquisa':'research','/comparar':'compare','/aplicacoes/fragrancias':'context','/desafios':'challenges'}.get(route)
   if name:page.screenshot(path=str(root/f'{name}-{width}.png'),full_page=True)
  if width==375:
   page.goto(base+'#/')
   page.get_by_role('button',name='Menu ☰',exact=True).click()
   assert page.get_by_role('button',name='Fechar',exact=True).get_attribute('aria-expanded')=='true'
   assert page.locator('#nav-menu').evaluate('(el)=>getComputedStyle(el).position')=='fixed'
   page.locator('#nav-menu').get_by_role('link',name='Pesquisa',exact=True).click()
   page.get_by_role('heading',name=routes['/pesquisa']).wait_for()
   assert page.get_by_role('button',name='Menu ☰',exact=True).get_attribute('aria-expanded')=='false'
  page.close()
 page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
 external=[]
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else (external.append(r.request.url),r.abort()))
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base+'#/aplicacoes/fragrancias')
 page.get_by_role('link',name='Adicionar à comparação').click()
 page.get_by_role('heading',name='Caderno de comparação.').wait_for()
 import re
 f=page.get_by_role('checkbox',name=re.compile('Fragrâncias'));a=page.get_by_role('checkbox',name=re.compile('Ambientes'));food=page.get_by_role('checkbox',name=re.compile('Alimentos'))
 assert f.is_checked() and a.is_checked() and not food.is_checked()
 assert page.locator('.result-count').inner_text()=='2 contextos na comparação'
 food.check()
 assert page.locator('.result-count').inner_text()=='3 contextos na comparação'
 page.get_by_role('radio',name=re.compile('Evidências necessárias')).check()
 page.get_by_role('heading',name='Evidências necessárias',exact=True).wait_for()
 page.locator('.compare-results details').first.locator('summary').click()
 assert page.locator('.compare-results details[open]').count()==1
 with page.expect_download() as d:page.get_by_role('button',name='Baixar caderno TXT').click()
 download=d.value
 assert download.suggested_filename=='microarome-caderno.txt'
 data=Path(download.path()).read_text()
 assert 'Evidências necessárias' in data and all(x in data for x in ('Ambientes','Alimentos','Fragrâncias'))
 assert 'Não é estudo experimental' in data and 'Limite:' in data
 assert page.get_by_text('Caderno gerado no navegador.').is_visible()
 a.uncheck();f.uncheck()
 assert page.get_by_text('Selecione mais um contexto.').is_visible()
 assert page.get_by_role('button',name='Baixar caderno TXT').count()==0
 page.get_by_role('button',name='Restaurar seleção').click()
 assert page.locator('.result-count').inner_text()=='2 contextos na comparação'
 page.goto(base+'#/desafios')
 page.locator('.challenge-list summary').first.click()
 assert page.locator('.challenge-list details[open]').count()==1
 page.goto(base+'#/glossario')
 search=page.get_by_role('searchbox');search.fill('evidencia')
 assert page.get_by_text('Evidência',exact=True).first.is_visible()
 search.fill('sem qualquer correspondencia')
 assert page.get_by_text('Nenhum termo encontrado.').is_visible()
 page.get_by_role('button',name='Limpar busca').click()
 assert page.get_by_role('status').inner_text()=='8 termos encontrados'
 page.goto(base+'#/investimento')
 page.get_by_role('button',name='R$ 250.000,00').click()
 assert page.locator('output').inner_text().endswith('250.000,00')
 with page.expect_download() as d:page.get_by_role('button',name='Baixar cenário TXT').click()
 assert '250.000,00' in Path(d.value.path()).read_text()
 assert page.evaluate('localStorage.length')==0
 assert not external,external
 assert not errors,errors
 print(f'Chromium: {len(routes)} rotas x 3 larguras = {len(routes)*3} verificações; títulos, ausência de overflow e erros; menu móvel, comparação 2–3 contextos, perspectivas, detalhes, TXT, restauração, busca e desafio; nenhuma solicitação externa ou localStorage no fluxo.')
 browser.close()
