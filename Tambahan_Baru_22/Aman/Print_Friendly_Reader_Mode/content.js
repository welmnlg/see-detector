function cleanForPrint() {
                document.querySelectorAll('header, footer, nav, aside').forEach(el => {
                    el.classList.add('print-clean-hide');
                });
            }
            console.log('[Print Friendly] Injected.');