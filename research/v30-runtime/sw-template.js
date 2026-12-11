'use strict';
const EXPECTED='__SHA256__',ROOT=self.registration.scope,ENTRY=new URL('index.html',ROOT).href,PREFIX='zhiguai-night-road:'+ROOT+':',CACHE=PREFIX+EXPECTED;
async function checked(response){if(!response.ok||response.type==='opaque')throw Error('shell HTTP');const bytes=await response.clone().arrayBuffer();const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');if(actual!==EXPECTED)throw Error('shell SHA256 mismatch');return response;}
self.addEventListener('install',e=>e.waitUntil((async()=>{const response=await checked(await fetch(ENTRY,{cache:'no-store'}));const cache=await caches.open(CACHE);await cache.put(ENTRY,response);await self.skipWaiting();})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(PREFIX)&&k!==CACHE)await caches.delete(k);await self.clients.claim();})()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||e.request.mode!=='navigate'||u.origin!==new URL(ROOT).origin||![new URL(ROOT).pathname,new URL(ENTRY).pathname].includes(u.pathname))return;
 e.respondWith((async()=>{try{const response=await fetch(e.request);if(response.ok)return response;}catch{}const cache=await caches.open(CACHE);return await cache.match(ENTRY)||Response.error();})());
});
