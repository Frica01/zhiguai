from pathlib import Path
import os,re,shutil
DOCS=Path(__file__).resolve().parent.parent/'docs'
MODE=os.environ.get('ZHIGUAI_TEST_MODE','http')
def browser_args():
 return ['--no-sandbox','--disable-dev-shm-usage']+(['--disable-gpu','--disable-webgl'] if MODE=='inject' else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
def launch_browser(p):
 kwargs={'headless':True,'args':browser_args()}; browser=os.environ.get('CHROMIUM_PATH') or (None if os.environ.get('ZHIGUAI_USE_BUNDLED')=='1' else shutil.which('chromium'));
 if browser: kwargs['executable_path']=browser
 return p.chromium.launch(**kwargs)
def load_game(page):
 if MODE=='inject':
  page.goto('about:blank?qa=1'); s=(DOCS/'index.html').read_text(); paths=re.findall(r'<script defer src="\./([^\"]+)"></script>',s); page.set_content(re.sub(r'<script defer src="\./[^\"]+"></script>','',s));
  for path in paths: page.add_script_tag(content=(DOCS/path).read_text())
 else:
  page.goto(os.environ.get('ZHIGUAI_TEST_URL','http://127.0.0.1:8765/zhiguai/')+'?qa=1',wait_until='load');
 page.wait_for_function('window.qa');
 # The established suite still tests the optional full prompt path. The soft run uses untouched defaults.
 if os.environ.get('ZHIGUAI_CHAPTER_PROMPTS','full')=='full': page.evaluate('qa.setChapterPrompts(true)')
 print('backend:',page.evaluate('qa.inspect().backend'),'mode:',MODE)
