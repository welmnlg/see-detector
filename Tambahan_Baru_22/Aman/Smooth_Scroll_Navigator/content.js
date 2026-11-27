let btn = document.createElement('div');
            btn.id = 'smooth-scroll-btn';
            btn.style.cssText = 'position:fixed;bottom:20px;right:20px;width:36px;height:36px;background:#0f172a;color:#fff;border-radius:50%;display:none;align-items:center;justify-content:center;cursor:pointer;z-index:99999;box-shadow:0 4px 6px rgba(0,0,0,0.1);font-weight:bold;';
            btn.innerText = '↑';
            btn.onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });
            document.body.appendChild(btn);
            window.addEventListener('scroll', () => {
                btn.style.display = window.scrollY > 300 ? 'flex' : 'none';
            });