# ba_meta require api 9

import bascenev1 as bs
import babase
from babase import Plugin
import traceback


MANAGER_NAME = "Jac"

CHECK_INTERVAL = 0.2
REPLY_DELAY = 1.0

# دیکشنری پاسخ‌ها: پیام -> (پاسخ اول، پاسخ تاخیری)
REPLIES = {
    "x":  ("test mod",  "1"),
    "xx": ("test mod2", "1"),
}


class ManagerBotPlugin(Plugin):

    def __init__(self):
        super().__init__()

        self._old_len = 0
        self._timer = None
        self._pending_timers = []

        # ثبت طول اولیه‌ی چت تا پیام‌های قدیمی پردازش نشوند
        try:
            self._old_len = len(bs.get_chat_messages())
        except Exception:
            self._old_len = 0

        try:
            self._timer = babase.apptimer(
                CHECK_INTERVAL,
                self._handle_chat,
                repeat=True,
            )
            bs.log("Manager Chat Bot Started!")
        except Exception:
            traceback.print_exc()

    # ------------------------------------------------------------------
    # حلقه‌ی اصلی بررسی چت
    # ------------------------------------------------------------------
    def _handle_chat(self):
        try:
            messages = list(bs.get_chat_messages())

            # اگر چت ریست شد (مثلاً scene عوض شد) طول کمتر می‌شود
            if len(messages) < self._old_len:
                self._old_len = 0

            new_messages = messages[self._old_len:]
            self._old_len = len(messages)

            for msg in new_messages:
                self._process_message(msg)

        except Exception:
            traceback.print_exc()

    # ------------------------------------------------------------------
    # پردازش یک پیام
    # ------------------------------------------------------------------
    def _process_message(self, msg):
        try:
            sender, body = self._parse_message(msg)
            if sender is None:
                return

            # فقط مدیر دقیقاً با همان نام مجاز است
            if sender.casefold() != MANAGER_NAME.casefold():
                return

            key = body.strip().lower()
            reply = REPLIES.get(key)
            if reply is None:
                return

            first, second = reply

            self._safe_chat(first)

            timer = babase.apptimer(
                REPLY_DELAY,
                lambda s=second: self._safe_chat(s),
            )
            self._pending_timers.append(timer)

            # پاکسازی تایمرهای تمام‌شده
            self._pending_timers = [
                t for t in self._pending_timers if t is not None
            ]

        except Exception:
            traceback.print_exc()

    # ------------------------------------------------------------------
    # استخراج (sender, body) از پیام — پشتیبانی از str و dict
    # ------------------------------------------------------------------
    def _parse_message(self, msg):
        # حالت dict (بعضی نسخه‌های API 9)
        if isinstance(msg, dict):
            sender = (
                msg.get("user")
                or msg.get("sender")
                or msg.get("name")
                or ""
            )
            body = (
                msg.get("body")
                or msg.get("raw_message")
                or msg.get("message")
                or ""
            )
            sender = str(sender).strip()
            body = str(body).strip()

            # فیلتر پیام‌های سرور
            if not sender or sender.lower() == "server":
                return None, None
            return sender, body

        # حالت رشته
        if isinstance(msg, str):
            raw = msg.strip()
            if ":" not in raw:
                return None, None

            sender, _, body = raw.partition(":")
            sender = sender.strip()
            body = body.strip()

            # فیلتر پیام‌های سرور / خالی
            if not sender or sender.lower() == "server":
                return None, None
            return sender, body

        return None, None

    # ------------------------------------------------------------------
    # ارسال امن پیام به چت
    # ------------------------------------------------------------------
    def _safe_chat(self, text):
        try:
            bs.chatmessage(text)
        except Exception:
            traceback.print_exc()

    # ------------------------------------------------------------------
    # پاکسازی هنگام خاموش شدن / reload پلاگین
    # ------------------------------------------------------------------
    def on_app_shutdown(self):
        self._timer = None
        self._pending_timers.clear()


# ba_meta export plugin
class ManagerBotPluginExport(ManagerBotPlugin):
    pass