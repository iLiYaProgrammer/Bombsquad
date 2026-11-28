# ba_meta require api 9
# Manager Chat Bot - BombSquad API 9
# Install this file ONLY on the bot account.

import babase
import bascenev1 as bs


MANAGER_NAME = "Khodeiliya"
POLL_INTERVAL = 0.25
REPLY_DELAY = 1.0


# ba_meta export babase.Plugin
class ManagerChatBotPlugin(babase.Plugin):
    """Respond to x/xx sent by the configured manager account."""

    def __init__(self):
        super().__init__()
        self._last_messages = self._read_messages()
        self._timer = babase.apptimer(
            POLL_INTERVAL, self._poll_chat, repeat=True
        )
        print("[ManagerChatBot] Started. Manager:", MANAGER_NAME)

    @staticmethod
    def _read_messages():
        try:
            messages = bs.get_chat_messages()
            return list(messages) if messages else []
        except Exception as exc:
            print("[ManagerChatBot] Could not read chat:", exc)
            return []

    @staticmethod
    def _new_messages(previous, current):
        if not current:
            return []
        if not previous:
            return current

        limit = min(len(previous), len(current))
        for size in range(limit, 0, -1):
            if previous[-size:] == current[:size]:
                return current[size:]

        # Chat history may have been cleared or rotated.
        return [current[-1]] if current[-1] != previous[-1] else []

    def _poll_chat(self):
        try:
            current = self._read_messages()
            added = self._new_messages(self._last_messages, current)
            self._last_messages = current[:]

            for line in added:
                self._handle_line(line)
        except Exception as exc:
            print("[ManagerChatBot] Poll error:", exc)

    def _handle_line(self, line):
        if not isinstance(line, str):
            return
        if "Server" in line or "Server:" in line:
            return
        if ": " not in line:
            return

        sender, message = line.split(": ", 1)
        sender = sender.strip()
        message = message.strip().casefold()

        if MANAGER_NAME.casefold() not in sender.casefold():
            return

        if message == "x":
            self._reply("test mod")
        elif message == "xx":
            self._reply("test mod2")

    @staticmethod
    def _reply(first_message):
        bs.chatmessage(first_message)
        babase.apptimer(
            REPLY_DELAY,
            lambda: bs.chatmessage("1")
        )

