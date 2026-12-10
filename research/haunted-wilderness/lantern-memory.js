// Lamp memory: optional cross-chapter connection through the existing lore panel.
 if(v&&selectedLore==='lamp'){
  const p=document.createElement('section');p.id='lanternMemoryNote';p.style.cssText='margin:12px 0 6px;padding:10px 12px;border-left:2px solid #d5a766;background:rgba(145,101,46,.14);color:#f0dfb9;line-height:1.65;white-space:normal';
  const h=document.createElement('strong');h.textContent='灯火照幽 · 原创虚构';h.style.cssText='display:block;color:#e8c484;font-size:13px;margin-bottom:5px';
  const previous=Array.from(document.querySelectorAll('#loreList [data-lore]')).find(b=>b.dataset.lore==='real-guardian'&&!b.disabled);
  const t=document.createElement('p');t.style.margin='0';
  t.textContent=previous?'荒山那尊镇墓兽仍在月下，古村这一盏灯却为归人而亮。青火不知来处，灯火自有人守。是谁在等你，还是你自己忘记了归途？':'荒山的夜风尚在耳边，古村一盏灯静静亮着。青火不知来处，灯火自有人守。此处是否曾是你的归途？';
  p.append(h,t);
  if(previous){const b=document.createElement('button');b.type='button';b.id='lanternRecallGuardian';b.textContent='回看荒山镇墓兽';b.style.cssText='margin:8px 0 0;padding:8px 12px;min-height:38px;border:1px solid #b8945e;border-radius:8px;background:transparent;color:#ead1a0;font:inherit;cursor:pointer';b.addEventListener('click',()=>{const target=Array.from(document.querySelectorAll('#loreList [data-lore]')).find(e=>e.dataset.lore==='real-guardian'&&!e.disabled);if(target)target.click();});p.append(b);}
  document.getElementById('loreBody').append(p);
  const f=document.createElement('figure');f.id='lanternRealReference';f.style.cssText='margin:10px 0;text-align:center';
  const im=document.createElement('img');im.src='__LAMP_DATA__';im.alt='西汉青铜雁足灯，大都会艺术博物馆藏';im.style.cssText='display:block;width:100%;max-height:35vh;object-fit:contain;border-radius:8px';
  const c=document.createElement('figcaption');c.style.cssText='font-size:12px;line-height:1.5;margin:6px 0;color:#d5c6ae';c.textContent='【实】西汉青铜雁足灯，公元前2—1世纪，青铜，高10.8厘米。馆藏编号1991.340，Public Domain。游戏古村灯笼为原创演绎，并非该器物的复原。';
  const a=document.createElement('a');a.href='https://www.metmuseum.org/art/collection/search/36442';a.target='_blank';a.rel='noopener noreferrer';a.textContent='真实器物出处 · The Met';a.style.cssText='display:block;font-size:12px';
  f.append(im,c,a);source.append(f);
 }
