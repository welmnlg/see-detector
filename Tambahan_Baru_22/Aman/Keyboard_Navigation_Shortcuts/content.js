document.addEventListener('keydown', (e) => {
                if (['input', 'textarea'].includes(document.activeElement.tagName.toLowerCase())) return;
                if (e.key === 'j') window.scrollBy({ top: 100, behavior: 'smooth' });
                if (e.key === 'k') window.scrollBy({ top: -100, behavior: 'smooth' });
            });