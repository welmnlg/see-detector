chrome.runtime.onInstalled.addListener(() => {
                chrome.storage.local.set({ themeColor: '#faf8f5', fontSize: '16px' });
            });