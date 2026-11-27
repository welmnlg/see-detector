chrome.alarms.create('eyeReminder', { periodInMinutes: 20 });
            chrome.alarms.onAlarm.addListener((alarm) => {
                if (alarm.name === 'eyeReminder') {
                    console.log('[Eye Care] 20-20-20 notification triggered.');
                }
            });