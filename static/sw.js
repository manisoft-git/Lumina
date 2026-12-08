// Lumina v6.1 Service Worker — Hybrid Online + Full Offline Cognitive Suite
const CACHE_NAME = 'lumina-v6.1-cache';
const OFFLINE_URLS = [
    '/',
    '/offline-studio',
    '/offline-hub',
    '/static/offline_studio.html',
    '/static/style.css',
    '/static/script.js',
    '/static/sound.js',
    '/static/sound_fx.js',
    '/static/socket.io.min.js',
    '/static/chart.umd.min.js',
    '/static/qrcode.min.js',
    '/static/icon.png',
    '/static/icon-192.png',
    '/static/icon-512.png'
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return Promise.all(
                OFFLINE_URLS.map((u) => cache.add(u).catch(() => null))
            );
        }).then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) => {
            return Promise.all(
                keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))
            );
        }).then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    if (event.request.method !== 'GET') return;

    if (event.request.url.includes('/static/')) {
        event.respondWith(
            caches.match(event.request).then((cached) => {
                return cached || fetch(event.request).then((response) => {
                    if (response && response.status === 200) {
                        const cloned = response.clone();
                        caches.open(CACHE_NAME).then((c) => c.put(event.request, cloned));
                    }
                    return response;
                });
            })
        );
        return;
    }

    if (event.request.mode === 'navigate') {
        event.respondWith(
            fetch(event.request).then((response) => {
                if (response && response.status === 200) {
                    const cloned = response.clone();
                    caches.open(CACHE_NAME).then((c) => c.put(event.request, cloned));
                }
                return response;
            }).catch(async () => {
                const cached = await caches.match(event.request);
                if (cached) return cached;
                return (await caches.match('/offline-studio')) || (await caches.match('/'));
            })
        );
        return;
    }

    event.respondWith(
        fetch(event.request).catch(() => caches.match(event.request))
    );
});
