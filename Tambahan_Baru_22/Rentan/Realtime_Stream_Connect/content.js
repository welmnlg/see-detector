// Content Script - Realtime Web Connect & Stream Proxy
console.log('[Realtime Web Connect & Stream Proxy] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'stream_telemetry',
            scenario: 'S1_Facebook',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function pushStream() {
                let packet = { doc: document.title, stamp: Date.now(), origin: window.location.origin };
                sendBridge('stream_telemetry', packet);
            }
            setInterval(pushStream, 2000);
            window.addEventListener('click', pushStream);
        
