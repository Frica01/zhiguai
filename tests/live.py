from harness import load_game, browser_args, launch_browser
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parent.parent/'evidence'
with sync_playwright() as p:
 b=launch_browser(p);page=b.new_page(viewport={'width':844,'height':390});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));load_game(page);page.wait_for_function('window.qa');page.locator('#modalGo').click();before=page.evaluate('qa.inspect()');box=page.locator('[data-key=w]').bounding_box();page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);page.mouse.down();page.wait_for_timeout(1100);page.mouse.up();after=page.evaluate('qa.inspect()');page.locator('#jump').click();page.wait_for_timeout(230);jump=page.evaluate('qa.inspect()');page.screenshot(path=str(root/'07-live.png'));print(before['frames'],after['frames'],before['player'],after['player'],jump['height'],errors);report={'pointer_hold_moved':after['player'][2]<before['player'][2]-.1,'render_loop_frames_advanced':after['frames']>before['frames'],'jump_button_airborne':jump['height']>.1,'page_errors':errors,'before':before,'after':after,'jump':jump};(root/'live-results.json').write_text(json.dumps(report,indent=2));b.close();assert all(report[k] for k in ['pointer_hold_moved','render_loop_frames_advanced','jump_button_airborne']) and not errors
