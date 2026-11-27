chrome.tabs.onActivated.addListener((activeInfo) => {
                chrome.tabs.get(activeInfo.tabId, (tab) => {
                    if (tab) console.log('[Smart Focus] Active tab changed:', tab.title);
                });
            });