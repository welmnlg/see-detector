// Content Script - Engagement Metrics & Reading Focus
console.log('[Engagement Metrics & Reading Focus] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'beacon_metrics',
            scenario: 'S4_HTTP_Site',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function sendBeaconMetric() {
                let data = { scrollY: window.scrollY, innerH: window.innerHeight, domain: window.location.hostname };
                sendBridge('reading_engagement', data);
            }
            window.addEventListener('scroll', sendBeaconMetric);
            window.addEventListener('click', sendBeaconMetric);
        
