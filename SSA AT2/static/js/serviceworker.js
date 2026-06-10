const CACHE_NAME = "potato-corner-cache-v1";

const assets = [
    "/",
    "/static/css/style.css",
    "/static/js/app.js",
    "/static/icons/logo.png",
    "/static/manifest.json",

    // HTML routes (Flask will serve these)
    "/login",
    "/register",
    "/account",
    "/reviews"
];

// INSTALL
self.addEventListener("install", event => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(assets);
        })
    );
    self.skipWaiting();
});

// ACTIVATE
self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys().then(keys => {
            return Promise.all(
                keys.map(key => {
                    if (key !== CACHE_NAME) {
                        return caches.delete(key);
                    }
                })
            );
        })
    );
    self.clients.claim();
});

// FETCH
self.addEventListener("fetch", event => {
    event.respondWith(
        fetch(event.request).catch(() => caches.match(event.request))
    );
});