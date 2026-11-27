document.querySelectorAll('img').forEach(img => {
                img.title = (img.naturalWidth || img.width) + 'x' + (img.naturalHeight || img.height);
            });