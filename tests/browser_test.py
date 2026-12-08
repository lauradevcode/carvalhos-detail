"""Teste de navegador com API simulada, sem alterar Supabase remoto.
Requer Python, playwright e Chromium. Execute na raiz: python tests/browser_test.py
"""
import json, pathlib, subprocess, sys, time, mimetypes
from urllib.parse import urlparse, unquote
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
port=8766
server=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--directory',str(root)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.6)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1440,'height':960})
  content=json.loads((root/'content.json').read_text())['defaults']; state={'content':content,'revision':1,'updated_at':'2026-12-08T12:00:00Z'}; errors=[]; denied=False
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort())
  def serve(r):
   path=unquote(urlparse(r.request.url).path).lstrip('/')
   file=root/path
   if file.is_dir():file=file/'index.html'
   if not file.is_file():return r.fulfill(status=404,body='Not found')
   return r.fulfill(status=200,content_type=mimetypes.guess_type(str(file))[0] or 'application/octet-stream',body=file.read_bytes())
  page.route('https://carvalhos.test/**',serve)
  page.route('**/config.js',lambda r:r.fulfill(content_type='application/javascript',body="window.CARVALHOS_CONFIG={url:'https://mock.supabase.co',key:'sb_publishable_test'}"))
  def handler(r):
   url=r.request.url; method=r.request.method
   cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'GET,POST,PUT,OPTIONS'}
   if method=='OPTIONS':return r.fulfill(status=204,headers=cors,body='')
   if '/auth/v1/token' in url: data={'access_token':'mock-token','refresh_token':'mock-refresh','expires_in':3600,'user':{'email':'teste@example.com'}}
   elif 'cms_is_admin' in url:data=not denied
   elif 'cms_save' in url:
    payload=r.request.post_data_json;assert payload['p_revision']==state['revision'];assert r.request.headers.get('authorization')=='Bearer mock-token';state.update(content=payload['p_content'],revision=state['revision']+1);data=state['revision']
   elif 'cms_content' in url:data=[state]
   elif 'cms_revisions' in url:data=[{'revision':1,'created_at':state['updated_at'],'content':content}]
   elif '/storage/v1/object/' in url:data={'Key':'mock'}
   else:data={}
   r.fulfill(status=200,headers=cors,content_type='application/json',body=json.dumps(data))
  page.route('https://mock.supabase.co/**',handler)
  url='https://carvalhos.test'
  page.goto(url+'/');page.locator('h1').wait_for();assert 'Seu carro merece' in page.locator('h1').inner_text();assert page.locator('#servicos .card').count()==6
  page.goto(url+'/admin/');page.locator('[name=email]').fill('teste@example.com');page.locator('[name=password]').fill('senha12345');page.get_by_role('button',name='Entrar no painel').click();page.locator('#app').wait_for();page.get_by_role('button',name='Pular',exact=True).click();assert not page.locator('#login').is_visible()
  page.get_by_role('button',name='Página inicial',exact=True).click();page.get_by_label('Título principal',exact=True).fill('Título de teste CMS');page.wait_for_timeout(600);assert 'Título de teste CMS' in page.frame_locator('#preview').locator('h1').inner_text();assert state['revision']==1
  page.get_by_role('button',name='Salvar e publicar').click();page.get_by_text('Alterações publicadas com sucesso!',exact=False).wait_for();assert state['revision']==2
  page.get_by_role('button',name='Contato',exact=True).click();page.get_by_label('WhatsApp / telefone',exact=True).fill('5569999999999');page.get_by_role('button',name='Salvar e publicar').click();page.get_by_text('Alterações publicadas com sucesso!',exact=False).wait_for();page.wait_for_timeout(300);assert state['revision']==3
  page.get_by_role('button',name='Serviços',exact=True).click();page.get_by_role('button',name='+ Adicionar serviço').click();page.get_by_label('Nome do serviço',exact=True).last.fill('Serviço de teste');page.get_by_label('Descrição',exact=True).last.fill('Descrição de teste');page.get_by_label('Visível no site',exact=True).last.check();page.get_by_role('button',name='Salvar e publicar').click();page.wait_for_timeout(500);assert state['revision']==4
  page.get_by_role('button',name='Marca',exact=True).click();page.get_by_label('Enviar Logotipo').set_input_files(str(root/'assets'/'68d0ef3258c02b0b.jpg'));page.get_by_text('Arquivo enviado. Clique em Salvar e publicar.').wait_for();page.get_by_role('button',name='Salvar e publicar').click();page.wait_for_timeout(500);assert state['revision']==5
  page.get_by_role('button',name='Histórico',exact=True).click();page.get_by_role('button',name='Carregar',exact=True).first.click();page.get_by_text('Versão carregada na prévia.',exact=False).wait_for();assert state['revision']==5
  page.get_by_role('button',name='Página inicial',exact=True).click();page.screenshot(path='/tmp/carvalhos-admin-test.png',full_page=False)
  page.once('dialog',lambda d:d.accept());page.get_by_role('button',name='Sair da conta').click();page.locator('#login').wait_for();page.goto(url+'/');page.wait_for_timeout(400);assert 'Título de teste CMS' in page.locator('h1').inner_text();assert page.locator('#servicos .card').count()==7;assert '5569999999999' in page.locator('.wpp').get_attribute('href');
  denied=True;page.goto(url+'/admin/');page.locator('[name=email]').fill('teste@example.com');page.locator('[name=password]').fill('senha12345');page.get_by_role('button',name='Entrar no painel').click();page.get_by_text('Esta conta não tem permissão',exact=False).wait_for();assert not page.locator('#app').is_visible()
  assert not errors, errors
  print('PASSOU: renderização pública, autenticação e recusa simuladas, prévia, publicação, atualização pública, contato, inclusão de serviço, upload, histórico e logout; sem exceções JavaScript.')
  browser.close()
finally:
 server.terminate();server.wait()
