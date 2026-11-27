chrome.runtime.onMessage.addListener((msg) => {
                if (msg.action === 'REST_EYES') {
                    console.log('[Eye Care] Rest reminder received.');
                }
            });