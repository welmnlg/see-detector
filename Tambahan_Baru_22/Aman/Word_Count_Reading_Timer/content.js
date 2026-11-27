function calculateStats() {
                let text = document.body ? document.body.innerText : '';
                let words = text.trim().split(/\s+/).filter(w => w.length > 0).length;
                let minutes = Math.ceil(words / 200);
                chrome.storage.local.set({ lastWordCount: words, estReadingTime: minutes });
            }
            window.addEventListener('load', calculateStats);