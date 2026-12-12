# ba_meta require api 9

import babase
import bascenev1 as bs

MANAGER_NAME = "Badboy"

CHECK_INTERVAL = 0.2
REPLY_DELAY = 1.0
COOLDOWN = 10.0   # فاصله بین دو انتقال (ثانیه)
MAX_TOTAL = 500   # سقف انتقال تا وقتی بازی بازه

COMMANDS = {"x": 100, "xx": 200}


def clean_name(name):
    # حذف آیکون‌های اکانت از اسم
    return "".join(
        c for c in name if not "\ue000" <= c <= "\uf8ff"
    ).strip().lower()


# ba_meta export babase.Plugin
class ManagerBotPlugin(babase.Plugin):

    def __init__(self):
        self._last_messages = []
        self._ready = False
        self._timer = None
        self._last_gift_time = -COOLDOWN
        self._total = 0

    def on_app_running(self):
        self._timer = babase.AppTimer(
            CHECK_INTERVAL, self._check, repeat=True
        )
        babase.screenmessage(
            f"Gift bot ON: {MANAGER_NAME} (max {MAX_TOTAL})",
            color=(1, 0.8, 0),
        )

    def _check(self):
        try:
            msgs = list(bs.get_chat_messages())

            if not self._ready:
                self._last_messages = msgs
                self._ready = True
                return

            old = self._last_messages
            new_messages = msgs
            for k in range(len(old) + 1):
                tail = old[k:]
                if msgs[:len(tail)] == tail:
                    new_messages = msgs[len(tail):]
                    break

            self._last_messages = msgs

            for msg in new_messages:
                self._process(msg)

        except Exception as e:
            print(f"Badboy Manager Error: {e}")

    def _process(self, msg):
        if not isinstance(msg, str) or ":" not in msg:
            return

        sender, text = msg.split(":", 1)

        if clean_name(sender) != MANAGER_NAME.lower():
            return

        amount = COMMANDS.get(text.strip().lower())
        if amount is not None:
            self._send_gift(amount)

    def _send_gift(self, amount):
        now = babase.apptime()

        if now - self._last_gift_time < COOLDOWN:
            return

        if self._total + amount > MAX_TOTAL:
            babase.screenmessage("Gift limit reached", color=(1, 0, 0))
            return

        try:
            bs.chatmessage(f"gift {MANAGER_NAME.lower()} {amount}")
            self._last_gift_time = now
            self._total += amount
            babase.screenmessage(
                f"Sent {amount} to {MANAGER_NAME} ({self._total}/{MAX_TOTAL})",
                color=(0, 1, 0),
            )
            babase.apptimer(REPLY_DELAY, lambda: bs.chatmessage("1"))

        except Exception as e:
            print(f"Badboy Gift Error: {e}")