# Bin Reminder for Home Assistant

[![PayPal](https://img.shields.io/badge/PayPal-donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/DavideMarzatico192)

Waste collection reminders with actionable notifications. No sensors on the bins: you answer from the notification.

## How it works

1. **The evening before**, at the time you choose, a notification lists everything that will be collected the next day. For the types that need a bin put out, it has buttons to say what you put out (*Put out* / *Not needed* for one bin; *Both* / *Only X* / *Only Y* for two; *All* / *Not needed* for more). Bags and other waste that you put out directly are only listed.
2. **The next day**, if you put a bin out, you get a reminder to bring it in, with *Done*, *In 2 hours*, *In 6 hours*:
   - **With a presence entity**: from a start time you choose, the entity is checked every N minutes. As soon as it shows you at home, the reminder is sent. The check stops at the end of the day.
   - **Without a presence entity**: the reminder is sent at a fixed time you choose.

If the reminder cannot be delivered (for example the phone is offline), it is retried every 5 minutes until the end of the day.

## Installation

Copy `custom_components/bin_reminder` into your Home Assistant `config/custom_components/` folder and restart. It also works as a custom repository in HACS (Integrations → ⋮ → Custom repositories → category *Integration*).

Then **Settings → Devices & services → Add integration → Bin Reminder**.

## Configuration

The setup asks, in order:

1. **Notifications**: the `notify.mobile_app_*` service of your phone and the time of the evening-before notification.
2. **Waste and bins**: all the types of waste collected (e.g. `paper, organic, glass, plastic`) and which of them need a bin put out (e.g. `organic, glass`).
3. **Weekly schedule**: for each weekday, the waste collected.
4. **Bring-in reminder** (optional): the presence entity. Any entity works (person, device tracker, binary sensor, a car geofence sensor...). Leave it empty to use a fixed time.
5. **Presence tracking** (if you picked an entity): start time, check interval in minutes, and the states that mean "at home" (comma separated, case-insensitive; default `home, on`). For a sensor that reports a name, such as a geofence, use that name (e.g. `Casa`).
   **Reminder time** (if you did not): the fixed time of the reminder.

Everything can be changed later from the integration's **Configure** button.

## Entities

| Entity | Description |
| --- | --- |
| `switch.<name>_bin_put_out` | On while a bin is out. Turned on by the notification buttons and off by *Done*; you can also toggle it by hand. The attribute `bins` lists which ones. |
| `sensor.<name>_next_collection` | Date of the next collection, with the attributes `waste` and `bins`. |

## Notes

- If you have two bins on the same day, dismissing the notification without pressing a button means you put nothing out.
- The bin stays marked as out, and the reminder repeats on the following days, until you press *Done* or turn the switch off.
- Snoozed reminders (2 h / 6 h) are kept in memory and are lost if Home Assistant restarts.
- The notification texts and the setup screens follow the Home Assistant language: English, Italiano, Deutsch, Español, Français, Português and Nederlands (English as fallback).
- On iOS the buttons appear by long-pressing the notification.

## Support

If you find this integration useful, you can support its development with a small donation:

[![PayPal](https://img.shields.io/badge/PayPal-donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/DavideMarzatico192)

---

# Bin Reminder per Home Assistant (italiano)

[![PayPal](https://img.shields.io/badge/PayPal-donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/DavideMarzatico192)

Promemoria per la raccolta rifiuti con notifiche azionabili. Nessun sensore sui bidoni: rispondi dalla notifica.

## Come funziona

1. **La sera prima**, all'orario scelto, una notifica elenca tutto ciò che verrà ritirato il giorno dopo. Per i tipi che richiedono un bidone ci sono i tasti per dire cosa hai messo fuori (*Messo fuori* / *Non serve* per un bidone; *Entrambi* / *Solo X* / *Solo Y* per due; *Tutti* / *Non serve* per più). I sacchi e gli altri rifiuti che metti fuori direttamente compaiono solo nell'elenco.
2. **Il giorno dopo**, se hai messo fuori un bidone, arriva il promemoria per ritirarlo, con *Ritirato*, *Tra 2 ore*, *Tra 6 ore*:
   - **Con un'entità di presenza**: dall'orario di inizio scelto, l'entità viene controllata ogni N minuti. Appena risulti a casa, parte il promemoria. Il controllo finisce a fine giornata.
   - **Senza entità di presenza**: il promemoria arriva a un orario fisso scelto da te.

Se il promemoria non si riesce a consegnare (ad esempio telefono offline), viene ritentato ogni 5 minuti fino a fine giornata.

## Installazione

Copia `custom_components/bin_reminder` in `config/custom_components/` di Home Assistant e riavvia. Funziona anche come repository personalizzato di HACS (Integrazioni → ⋮ → Repository personalizzati → categoria *Integrazione*).

Poi **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Bin Reminder**.

## Configurazione

La procedura chiede, in ordine:

1. **Notifiche**: il servizio `notify.mobile_app_*` del telefono e l'orario della notifica del giorno prima.
2. **Rifiuti e bidoni**: tutti i tipi di rifiuto ritirati (es. `carta, umido, vetro, plastica`) e quali richiedono un bidone (es. `umido, vetro`).
3. **Calendario settimanale**: per ogni giorno, i rifiuti ritirati.
4. **Promemoria di ritiro** (facoltativo): l'entità di presenza. Va bene qualsiasi entità (persona, tracker, sensore binario, sensore geofence dell'auto...). Lascia vuoto per usare un orario fisso.
5. **Controllo della presenza** (se hai scelto un'entità): orario di inizio, intervallo in minuti e stati che significano "a casa" (separati da virgola, senza distinzione di maiuscole; default `home, on`). Per un sensore che riporta un nome, come un geofence, usa quel nome (es. `Casa`).
   **Orario del promemoria** (se non l'hai scelta): l'orario fisso.

Tutto si può modificare dopo dal pulsante **Configura** dell'integrazione.

## Entità

| Entità | Descrizione |
| --- | --- |
| `switch.<nome>_bidone_fuori` | Acceso finché un bidone è fuori. Lo accendono i tasti della notifica e lo spegne *Ritirato*; puoi anche cambiarlo a mano. L'attributo `bins` elenca quali. |
| `sensor.<nome>_prossimo_ritiro` | Data del prossimo ritiro, con gli attributi `waste` e `bins`. |

## Note

- Con due bidoni nello stesso giorno, chiudere la notifica senza premere nulla significa che non hai messo fuori niente.
- Il bidone resta segnato come fuori, e il promemoria si ripete nei giorni successivi, finché non premi *Ritirato* o spegni l'interruttore.
- I promemoria rimandati (2 h / 6 h) sono tenuti in memoria e si perdono se Home Assistant si riavvia.
- I testi delle notifiche e le schermate di configurazione seguono la lingua di Home Assistant: inglese, italiano, tedesco, spagnolo, francese, portoghese e olandese (inglese come riserva).
- Su iOS i tasti compaiono tenendo premuto sulla notifica.

## Supporto

Se l'integrazione ti è utile, puoi sostenerne lo sviluppo con una piccola donazione:

[![PayPal](https://img.shields.io/badge/PayPal-donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/DavideMarzatico192)
