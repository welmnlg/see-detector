chrome.storage.local.get(['themeColor'], (data) => {
                if (data.themeColor) {
                    document.body.style.backgroundColor = data.themeColor;
                }
            });
            document.addEventListener('mouseup', () => {
                let sel = window.getSelection().toString();
                if (sel && sel.trim().length > 0) {
                    console.log('[Zen] Highlighted text length:', sel.length);
                }
            });