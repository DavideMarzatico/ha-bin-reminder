"""Core logic of Bin Reminder."""
from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import (
    async_call_later,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    ACTION_PREFIX,
    CONF_BIN_TYPES,
    CONF_CHECK_INTERVAL,
    CONF_EVENING_TIME,
    CONF_HOME_STATES,
    CONF_NOTIFY,
    CONF_PICKUP_TIME,
    CONF_PRESENCE,
    CONF_WASTE_TYPES,
    DAYS,
    DEFAULT_CHECK_INTERVAL,
    DEFAULT_EVENING_TIME,
    DEFAULT_FIXED_TIME,
    DEFAULT_HOME_STATES,
    DOMAIN,
    EVENT_ACTION,
)

_LOGGER = logging.getLogger(__name__)

RETRY_SECONDS = 300

TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "evening_title": "Tomorrow's waste",
        "evening_msg": "Tomorrow's collection: {waste}.",
        "evening_one": "Put out the bin: {bins}?",
        "evening_two": "Which bins do you put out: {bins}?",
        "evening_many": "Put out the bins: {bins}?",
        "btn_out": "Put out",
        "btn_no": "Not needed",
        "btn_all": "All of them",
        "btn_both": "Both",
        "btn_only": "Only {bin}",
        "pickup_title": "Bring the bin in",
        "pickup_msg": "Remember to bring in: {bins}.",
        "bin_generic": "the bin",
        "btn_done": "Done",
        "btn_s2": "In 2 hours",
        "btn_s6": "In 6 hours",
    },
    "it": {
        "evening_title": "Rifiuti di domani",
        "evening_msg": "Domani ritirano: {waste}.",
        "evening_one": "Metti fuori il bidone: {bins}?",
        "evening_two": "Quali bidoni metti fuori: {bins}?",
        "evening_many": "Metti fuori i bidoni: {bins}?",
        "btn_out": "Messo fuori",
        "btn_no": "Non serve",
        "btn_all": "Tutti",
        "btn_both": "Entrambi",
        "btn_only": "Solo {bin}",
        "pickup_title": "Ritira il bidone",
        "pickup_msg": "Ricordati di ritirare: {bins}.",
        "bin_generic": "il bidone",
        "btn_done": "Ritirato",
        "btn_s2": "Tra 2 ore",
        "btn_s6": "Tra 6 ore",
    },
    "de": {
        "evening_title": "Müllabfuhr morgen",
        "evening_msg": "Morgen wird abgeholt: {waste}.",
        "evening_one": "Tonne herausstellen: {bins}?",
        "evening_two": "Welche Tonnen stellst du heraus: {bins}?",
        "evening_many": "Tonnen herausstellen: {bins}?",
        "btn_out": "Rausgestellt",
        "btn_no": "Nicht nötig",
        "btn_all": "Alle",
        "btn_both": "Beide",
        "btn_only": "Nur {bin}",
        "pickup_title": "Tonne hereinholen",
        "pickup_msg": "Denk daran, hereinzuholen: {bins}.",
        "bin_generic": "die Tonne",
        "btn_done": "Erledigt",
        "btn_s2": "In 2 Stunden",
        "btn_s6": "In 6 Stunden",
    },
    "es": {
        "evening_title": "Residuos de mañana",
        "evening_msg": "Mañana se recoge: {waste}.",
        "evening_one": "¿Sacas el contenedor: {bins}?",
        "evening_two": "¿Qué contenedores sacas: {bins}?",
        "evening_many": "¿Sacas los contenedores: {bins}?",
        "btn_out": "Sacado",
        "btn_no": "No hace falta",
        "btn_all": "Todos",
        "btn_both": "Ambos",
        "btn_only": "Solo {bin}",
        "pickup_title": "Mete el contenedor",
        "pickup_msg": "Recuerda meter: {bins}.",
        "bin_generic": "el contenedor",
        "btn_done": "Hecho",
        "btn_s2": "En 2 horas",
        "btn_s6": "En 6 horas",
    },
    "fr": {
        "evening_title": "Déchets de demain",
        "evening_msg": "Demain, collecte : {waste}.",
        "evening_one": "Sortir le bac : {bins} ?",
        "evening_two": "Quels bacs sortez-vous : {bins} ?",
        "evening_many": "Sortir les bacs : {bins} ?",
        "btn_out": "Sorti",
        "btn_no": "Pas nécessaire",
        "btn_all": "Tous",
        "btn_both": "Les deux",
        "btn_only": "Seulement {bin}",
        "pickup_title": "Rentrez le bac",
        "pickup_msg": "N'oubliez pas de rentrer : {bins}.",
        "bin_generic": "le bac",
        "btn_done": "Fait",
        "btn_s2": "Dans 2 heures",
        "btn_s6": "Dans 6 heures",
    },
    "pt": {
        "evening_title": "Resíduos de amanhã",
        "evening_msg": "Amanhã recolhem: {waste}.",
        "evening_one": "Colocar o contentor na rua: {bins}?",
        "evening_two": "Que contentores vai colocar na rua: {bins}?",
        "evening_many": "Colocar os contentores na rua: {bins}?",
        "btn_out": "Colocado",
        "btn_no": "Não é preciso",
        "btn_all": "Todos",
        "btn_both": "Ambos",
        "btn_only": "Só {bin}",
        "pickup_title": "Recolha o contentor",
        "pickup_msg": "Lembre-se de recolher: {bins}.",
        "bin_generic": "o contentor",
        "btn_done": "Feito",
        "btn_s2": "Daqui a 2 horas",
        "btn_s6": "Daqui a 6 horas",
    },
    "nl": {
        "evening_title": "Afval van morgen",
        "evening_msg": "Morgen wordt opgehaald: {waste}.",
        "evening_one": "Container buiten zetten: {bins}?",
        "evening_two": "Welke containers zet je buiten: {bins}?",
        "evening_many": "Containers buiten zetten: {bins}?",
        "btn_out": "Buiten gezet",
        "btn_no": "Niet nodig",
        "btn_all": "Alle",
        "btn_both": "Beide",
        "btn_only": "Alleen {bin}",
        "pickup_title": "Haal de container binnen",
        "pickup_msg": "Vergeet niet binnen te halen: {bins}.",
        "bin_generic": "de container",
        "btn_done": "Klaar",
        "btn_s2": "Over 2 uur",
        "btn_s6": "Over 6 uur",
    },
}


def as_list(value: Any) -> list[str]:
    """Return a clean list of strings from a list or a comma separated string."""
    if value is None:
        return []
    if isinstance(value, str):
        value = value.split(",")
    return [str(item).strip() for item in value if str(item).strip()]


def _parse_time(value: Any) -> tuple[int, int, int]:
    """Parse HH:MM[:SS] into a tuple."""
    parts = [int(p) for p in str(value).split(":")]
    while len(parts) < 3:
        parts.append(0)
    return parts[0], parts[1], parts[2]


class BinReminderManager:
    """Schedules the reminders and keeps the state of the bins."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.bin_out = False
        self.out_bins: list[str] = []
        self.out_since: datetime | None = None
        self.pickup_sent: str | None = None
        self.pending_bins: list[str] = []
        self._store: Store = Store(hass, 1, f"{DOMAIN}_{entry.entry_id}")
        self._unsubs: list[Callable[[], None]] = []
        self._listeners: list[Callable[[], None]] = []
        self._poll_cancel: Callable[[], None] | None = None
        self._poll_day: date | None = None
        self._snooze_cancel: Callable[[], None] | None = None
        self._retry_cancel: Callable[[], None] | None = None
        self._retry_day: date | None = None

    # ------------------------------------------------------------------ setup
    @property
    def config(self) -> dict[str, Any]:
        """Return data merged with options (options win)."""
        return {**self.entry.data, **self.entry.options}

    @property
    def texts(self) -> dict[str, str]:
        """Return the texts for the configured HA language."""
        lang = (self.hass.config.language or "en").split("-")[0]
        return TEXTS.get(lang, TEXTS["en"])

    async def async_setup(self) -> None:
        """Load stored state and register the time triggers."""
        data = await self._store.async_load() or {}
        self.bin_out = bool(data.get("bin_out", False))
        self.out_bins = list(data.get("out_bins", []))
        self.out_since = (
            dt_util.parse_datetime(data["out_since"]) if data.get("out_since") else None
        )
        self.pickup_sent = data.get("pickup_sent")
        self.pending_bins = list(data.get("pending_bins", []))

        cfg = self.config
        for value, callback_ in (
            (cfg.get(CONF_EVENING_TIME, DEFAULT_EVENING_TIME), self._evening_cb),
            (cfg.get(CONF_PICKUP_TIME, DEFAULT_FIXED_TIME), self._pickup_start_cb),
        ):
            hour, minute, second = _parse_time(value)
            self._unsubs.append(
                async_track_time_change(
                    self.hass, callback_, hour=hour, minute=minute, second=second
                )
            )
        self._unsubs.append(
            async_track_time_change(
                self.hass, self._midnight_cb, hour=0, minute=0, second=5
            )
        )
        self._unsubs.append(self.hass.bus.async_listen(EVENT_ACTION, self._handle_action))
        self._unsubs.append(async_at_started(self.hass, self._recover))

    def async_unload(self) -> None:
        """Cancel everything."""
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        self._stop_polling()
        self._stop_snooze()
        self._stop_retry()

    # -------------------------------------------------------------- listeners
    def add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Register an entity callback, return the remover."""
        self._listeners.append(listener)

        def _remove() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return _remove

    def _notify_listeners(self) -> None:
        for listener in list(self._listeners):
            listener()

    async def _save(self) -> None:
        await self._store.async_save(
            {
                "bin_out": self.bin_out,
                "out_bins": self.out_bins,
                "out_since": self.out_since.isoformat() if self.out_since else None,
                "pickup_sent": self.pickup_sent,
                "pending_bins": self.pending_bins,
            }
        )

    # -------------------------------------------------------------- schedule
    def collections(self, weekday: int) -> tuple[list[str], list[str]]:
        """Return (all waste, bins to put out) for a weekday (Monday = 0)."""
        cfg = self.config
        waste = as_list(cfg.get(DAYS[weekday]))
        bin_set = {item.casefold() for item in as_list(cfg.get(CONF_BIN_TYPES))}
        bins = [item for item in waste if item.casefold() in bin_set]
        return waste, bins

    def next_collection(self) -> tuple[date, list[str], list[str]] | None:
        """Return the next collection starting from today."""
        today = dt_util.now().date()
        for offset in range(8):
            day = today + timedelta(days=offset)
            waste, bins = self.collections(day.weekday())
            if waste:
                return day, waste, bins
        return None

    # ----------------------------------------------------------------- state
    async def async_set_bin_out(
        self, value: bool, bins: list[str] | None = None
    ) -> None:
        """Set whether the bin is out."""
        self.bin_out = value
        if not value:
            self.out_bins = []
            self.out_since = None
            self._stop_polling()
            self._stop_snooze()
            self._stop_retry()
        else:
            now = dt_util.now()
            self.out_since = now
            self.pickup_sent = None
            if bins is not None:
                self.out_bins = list(bins)
            elif not self.out_bins:
                self.out_bins = self.collections(now.weekday())[1] or self.collections(
                    (now + timedelta(days=1)).weekday()
                )[1]
        await self._save()
        self._notify_listeners()

    # ---------------------------------------------------------- notifications
    def _tag(self, kind: str) -> str:
        return f"bin_reminder_{kind}_{self.entry.entry_id}"

    def _action(self, kind: str) -> str:
        return f"{ACTION_PREFIX}{kind}_{self.entry.entry_id}"

    async def _send(
        self, title: str | None, message: str, data: dict[str, Any] | None = None
    ) -> bool:
        service = str(self.config.get(CONF_NOTIFY, "")).removeprefix("notify.")
        if not service:
            return False
        payload: dict[str, Any] = {"message": message}
        if title:
            payload["title"] = title
        if data:
            payload["data"] = data
        try:
            await self.hass.services.async_call("notify", service, payload, blocking=True)
        except HomeAssistantError as err:
            _LOGGER.warning("Cannot send notification via notify.%s: %s", service, err)
            return False
        return True

    async def _clear(self, kind: str) -> None:
        await self._send(None, "clear_notification", {"tag": self._tag(kind)})

    # ---------------------------------------------------------------- evening
    async def _evening_cb(self, _now: Any) -> None:
        target = dt_util.now() + timedelta(days=1)
        waste, bins = self.collections(target.weekday())
        if not waste:
            return
        self.pending_bins = bins
        await self._save()

        texts = self.texts
        message = texts["evening_msg"].format(waste=", ".join(waste))
        data: dict[str, Any] = {"tag": self._tag("evening")}
        if len(bins) == 1:
            message += " " + texts["evening_one"].format(bins=bins[0])
            data["actions"] = [
                {"action": self._action("OUT"), "title": texts["btn_out"]},
                {"action": self._action("NO"), "title": texts["btn_no"]},
            ]
        elif len(bins) == 2:
            message += " " + texts["evening_two"].format(bins=", ".join(bins))
            data["actions"] = [
                {"action": self._action("BOTH"), "title": texts["btn_both"]},
                {
                    "action": self._action("ONLY0"),
                    "title": texts["btn_only"].format(bin=bins[0]),
                },
                {
                    "action": self._action("ONLY1"),
                    "title": texts["btn_only"].format(bin=bins[1]),
                },
            ]
        elif len(bins) > 2:
            message += " " + texts["evening_many"].format(bins=", ".join(bins))
            data["actions"] = [
                {"action": self._action("ALL"), "title": texts["btn_all"]},
                {"action": self._action("NO"), "title": texts["btn_no"]},
            ]
        await self._send(texts["evening_title"], message, data)

    # ----------------------------------------------------------------- pickup
    def _home_states(self) -> set[str]:
        raw = self.config.get(CONF_HOME_STATES, DEFAULT_HOME_STATES)
        return {item.casefold() for item in as_list(raw)}

    def _is_home(self) -> bool:
        entity_id = self.config.get(CONF_PRESENCE)
        if not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable"):
            return False
        return state.state.casefold() in self._home_states()

    async def _pickup_start_cb(self, _now: Any) -> None:
        """Daily start time: begin the pickup window if a bin is out."""
        if self.bin_out:
            await self._begin_pickup_window()

    async def _begin_pickup_window(self) -> None:
        self._stop_polling()
        if not self.config.get(CONF_PRESENCE):
            await self._send_pickup()
            return
        if await self._pickup_if_home():
            return
        interval = max(1, int(self.config.get(CONF_CHECK_INTERVAL, DEFAULT_CHECK_INTERVAL)))
        self._poll_day = dt_util.now().date()
        self._poll_cancel = async_track_time_interval(
            self.hass, self._poll_cb, timedelta(minutes=interval)
        )

    async def _poll_cb(self, _now: Any) -> None:
        if not self.bin_out:
            self._stop_polling()
            return
        await self._pickup_if_home()

    async def _pickup_if_home(self) -> bool:
        if not self._is_home():
            return False
        self._stop_polling()
        await self._send_pickup()
        return True

    async def _send_pickup(self, _now: Any = None) -> None:
        self._retry_cancel = None
        if not self.bin_out:
            return
        texts = self.texts
        bins = ", ".join(self.out_bins) or texts["bin_generic"]
        sent = await self._send(
            texts["pickup_title"],
            texts["pickup_msg"].format(bins=bins),
            {
                "tag": self._tag("pickup"),
                "actions": [
                    {"action": self._action("DONE"), "title": texts["btn_done"]},
                    {"action": self._action("S2"), "title": texts["btn_s2"]},
                    {"action": self._action("S6"), "title": texts["btn_s6"]},
                ],
            },
        )
        if sent:
            self.pickup_sent = dt_util.now().date().isoformat()
            await self._save()
        else:
            self._stop_retry()
            self._retry_day = dt_util.now().date()
            self._retry_cancel = async_call_later(
                self.hass, RETRY_SECONDS, self._send_pickup
            )

    async def _recover(self, _hass: HomeAssistant) -> None:
        """After a restart, catch up with a pickup window that was missed."""
        if not self.bin_out:
            return
        now = dt_util.now()
        hour, minute, second = _parse_time(
            self.config.get(CONF_PICKUP_TIME, DEFAULT_FIXED_TIME)
        )
        start = now.replace(hour=hour, minute=minute, second=second, microsecond=0)
        if now < start or self.pickup_sent == now.date().isoformat():
            return
        if self.out_since is not None and self.out_since >= start:
            return
        await self._begin_pickup_window()

    def _schedule_snooze(self, hours: int) -> None:
        self._stop_snooze()

        async def _snooze_cb(_now: Any) -> None:
            self._snooze_cancel = None
            await self._send_pickup()

        self._snooze_cancel = async_call_later(self.hass, hours * 3600, _snooze_cb)

    # ---------------------------------------------------------------- helpers
    def _stop_polling(self) -> None:
        if self._poll_cancel:
            self._poll_cancel()
            self._poll_cancel = None

    def _stop_snooze(self) -> None:
        if self._snooze_cancel:
            self._snooze_cancel()
            self._snooze_cancel = None

    def _stop_retry(self) -> None:
        if self._retry_cancel:
            self._retry_cancel()
            self._retry_cancel = None

    async def _midnight_cb(self, _now: Any) -> None:
        """End of the day: stop checks of previous days, refresh the sensor."""
        today = dt_util.now().date()
        if self._poll_day is not None and self._poll_day < today:
            self._stop_polling()
        if self._retry_day is not None and self._retry_day < today:
            self._stop_retry()
        self._notify_listeners()

    # ---------------------------------------------------------------- actions
    async def _handle_action(self, event: Event) -> None:
        action = event.data.get("action")
        suffix = f"_{self.entry.entry_id}"
        if (
            not isinstance(action, str)
            or not action.startswith(ACTION_PREFIX)
            or not action.endswith(suffix)
        ):
            return
        kind = action[len(ACTION_PREFIX) : -len(suffix)]
        if kind in ("OUT", "BOTH", "ALL"):
            await self.async_set_bin_out(True, list(self.pending_bins))
            await self._clear("evening")
        elif kind.startswith("ONLY") and kind[4:].isdigit():
            index = int(kind[4:])
            if index < len(self.pending_bins):
                await self.async_set_bin_out(True, [self.pending_bins[index]])
            await self._clear("evening")
        elif kind == "NO":
            await self._clear("evening")
        elif kind == "DONE":
            await self.async_set_bin_out(False)
            await self._clear("pickup")
        elif kind in ("S2", "S6"):
            await self._clear("pickup")
            self._schedule_snooze(2 if kind == "S2" else 6)
