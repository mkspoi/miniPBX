var CACHE='soft-v55';
var ASSETS=['/root/soft/', '/root/soft/jssip.min.js','/root/soft/icon-192.png','/root/soft/icon-512.png','/root/soft/manifest.webmanifest'];
self.addEventListener('install',function(e){e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(ASSETS);}).then(function(){return self.skipWaiting();}));});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==CACHE;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener('fetch',function(e){if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).catch(function(){return caches.match(e.request);}));});
self.addEventListener('push',function(e){var d={};try{d=e.data.json();}catch(x){}
  var show=self.registration.showNotification(d.title||'Входящий звонок',{body:d.body||'',icon:'/root/soft/icon-192.png',badge:'/root/soft/icon-192.png',tag:'call',renotify:true,requireInteraction:true,interruptionLevel:'time-sensitive',data:{caller:d.caller||''}});
  var ping=clients.matchAll({type:'window',includeUncontrolled:true}).then(function(cs){cs.forEach(function(c){try{c.postMessage({type:'pushring',caller:d.caller||''});}catch(x){}});});
  e.waitUntil(Promise.all([show,ping]));});
self.addEventListener('notificationclick',function(e){e.notification.close();e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(function(cs){for(var i=0;i<cs.length;i++){if('focus' in cs[i]){try{cs[i].postMessage({type:'pushring',caller:(e.notification.data||{}).caller||''});}catch(x){}return cs[i].focus();}}return clients.openWindow('/root/soft/?pushring=1');}));});
