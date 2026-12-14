| Pravilo | Uvjet | Događaja u logu | Alarm |
|---|---|---|---|
| a | 5+ login_failed s iste IP adrese u 1 min | login_failed: 5 | okinut |
| b | 10+ access_denied istog korisnika u 5 min | access_denied: 11 | okinut |
| c | svaki upload_rejected | upload_rejected: 0 | **nadzor ne vidi** (aplikacija ne bilježi događaj) |
