<p align="center">
  <img src="docs/images/hero.png" alt="Bin Reminder: waste collection reminders for Home Assistant" width="100%">
</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom-orange.svg" alt="HACS Custom"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://ko-fi.com/marza28"><img src="https://img.shields.io/badge/Ko--fi-support-ff5e5b?logo=ko-fi&logoColor=white" alt="Support on Ko-fi"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=DavideMarzatico&repository=ha-bin-reminder&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open this repository in HACS."></a>
</p>

**Bin Reminder** asks you the evening before what you put out, and reminds you to bring the bin back in when you are home. **No sensors on the bins**: you answer from the notification, and everything is configured from the UI.

## How it works

<img src="docs/images/how-it-works.png" alt="The four steps: evening notification, tap an answer, wait until you are home, bring the bin in" width="100%">

### The evening before

At the time you choose you get the list of what is collected tomorrow, with buttons to say which bins you put out. Bags and other waste that you put out directly are only listed.

<table>
  <tr>
    <td align="center"><img src="docs/images/notification-evening.png" alt="Notification with Put out and Not needed buttons" width="420"><br><sub>One bin</sub></td>
    <td align="center"><img src="docs/images/notification-two-bins.png" alt="Notification with Both, Only organic and Only glass buttons" width="420"><br><sub>Two bins</sub></td>
  </tr>
</table>

With three or more bins the buttons are *All of them* / *Not needed*.

### The next day

<table>
  <tr>
    <td valign="top">

If you put a bin out, you get a reminder to bring it in, with *Done*, *In 2 hours* and *In 6 hours*.

- **With a presence entity**: from a start time you choose, it checks every N minutes and sends the reminder **as soon as you are home**.
- **Without one**: the reminder is sent at a **fixed time**.

    </td>
    <td><img src="docs/images/notification-pickup.png" alt="Notification reminding to bring the bin in, with Done and snooze buttons" width="420"></td>
  </tr>
</table>

<sub>The images are illustrations (Android style). On iOS the buttons appear by long-pressing the notification.</sub>

## Installation

**With HACS** (recommended)

1. Press the **Open in HACS** button above, or in HACS open **⋮ → Custom repositories** and add `https://github.com/DavideMarzatico/ha-bin-reminder` with category **Integration**.
2. Install **Bin Reminder** and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration → Bin Reminder**.

<details>
<summary>Manual installation</summary>

Copy the folder `custom_components/bin_reminder` into the `config/custom_components/` folder of your Home Assistant, restart, then add the integration as above.

</details>

Requires Home Assistant **2024.12** or newer and the **Companion app** on your phone (`notify.mobile_app_<your phone>`).

## Setup

<img src="docs/images/schedule.png" alt="Weekly schedule example: waste per day, with the types that need a bin highlighted" width="100%">

The setup asks, in order:

1. **Notifications**: your `notify.mobile_app_*` service and the time of the evening-before notification.
2. **Waste and bins**: all the types of waste collected (e.g. `paper, organic, glass, plastic`) and which of them need a bin put out (e.g. `organic, glass`).
3. **Weekly schedule**: the waste collected on each weekday.
4. **Presence** (optional): an entity that tells whether you are home. If you pick one, you also set the **start time**, how often to check, and the states that mean "at home". If you skip it, you set the **time of the reminder**.

Everything can be edited later with the **Configure** button of the integration.

<details>
<summary>Which presence entity and which "at home" states?</summary>

Any entity works. Set the "at home" states according to what it reports (comma separated, case-insensitive, default `home, on`):

| Entity | "At home" state |
| --- | --- |
| `person.*`, `device_tracker.*` | `home` |
| `binary_sensor.*` (presence) | `on` |
| a sensor that reports a name, e.g. a car geofence | that name, e.g. `Casa` |

If the entity is `unknown` or `unavailable` it counts as "not home" and is checked again at the next interval. The checks stop at the end of the day and start again the next day if the bin is still out.

</details>

## Entities

| Entity | Description |
| --- | --- |
| `switch.<name>_bin_put_out` | On while a bin is out. Turned on by the notification buttons and off by *Done*; you can also toggle it by hand. The attribute `bins` lists which ones. |
| `sensor.<name>_next_collection` | Date of the next collection. Attributes: `waste` (everything collected) and `bins` (the ones that need a bin). |

## Languages

Notifications and setup screens follow the Home Assistant language: English, Italiano, Deutsch, Español, Français, Português and Nederlands (English as fallback). Translations are in `custom_components/bin_reminder/translations/`: corrections and new languages are welcome.

<details>
<summary>Notes and troubleshooting</summary>

- The bin stays marked as out, and the reminder repeats on the following days, until you press *Done* or turn the switch off.
- With two bins on the same day, dismissing the notification without pressing a button means nothing was put out.
- If a notification cannot be delivered (for example the phone is offline), it is retried every 5 minutes until the end of the day.
- Snoozed reminders (2 h / 6 h) are kept in memory and are lost if Home Assistant restarts.
- Collection days are fixed by weekday: holiday changes are not handled, use the switch by hand in those cases.
- **No notification arrives**: check that `notify.mobile_app_...` exists under *Developer tools → Actions* and that the Companion app can receive notifications.
- **The reminder never arrives with a presence entity**: check in *Developer tools → States* what the entity reports when you are home, and that it matches one of the "at home" states.

</details>

## Support

If you find this integration useful, you can support its development:

[![Ko-fi](https://img.shields.io/badge/Ko--fi-support-ff5e5b?logo=ko-fi&logoColor=white)](https://ko-fi.com/marza28)

## License

[MIT](LICENSE)

---

<details>
<summary><b>Italiano</b></summary>

### Bin Reminder per Home Assistant

La sera prima ti chiede cosa metti fuori, e ti ricorda di ritirare il bidone quando sei a casa. **Nessun sensore sui bidoni**: rispondi dalla notifica, e tutto si configura da interfaccia.

1. **La sera prima**, all'orario scelto, una notifica elenca i rifiuti ritirati il giorno dopo, con i tasti per dire quali bidoni hai messo fuori. I sacchi e gli altri rifiuti che metti fuori direttamente compaiono solo nell'elenco.
2. **Il giorno dopo**, se hai messo fuori un bidone, arriva il promemoria per ritirarlo, con *Ritirato*, *Tra 2 ore* e *Tra 6 ore*:
   - **con un'entità di presenza** (persona, tracker, sensore, geofence dell'auto) controlla ogni N minuti dall'orario di inizio e ti avvisa appena sei a casa;
   - **senza entità** ti avvisa a un orario fisso.

**Installazione**: premi il pulsante **Open in HACS** in alto, oppure in HACS apri **⋮ → Repository personalizzati**, aggiungi `https://github.com/DavideMarzatico/ha-bin-reminder` come **Integrazione**, installa e riavvia. Poi **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Bin Reminder**. Servono Home Assistant 2024.12 o più recente e l'app Companion sul telefono.

**Configurazione**: servizio di notifica e orario della sera prima, tipi di rifiuto e quali richiedono un bidone, calendario settimanale, poi presenza (facoltativa) oppure orario fisso. Per un sensore che riporta un nome, come un geofence, indica quel nome come stato "a casa" (es. `Casa`).

Il bidone resta segnato come fuori, e il promemoria si ripete nei giorni successivi, finché non premi *Ritirato*.

</details>
