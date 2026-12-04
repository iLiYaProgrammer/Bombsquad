# ba_meta require api 9
# ba_meta export plugin

import babase
import bascenev1 as bs


MANAGER_NAME = 'Khodeiliya'

POLL_INTERVAL = 0.3
REPLY_DELAY = 1.0


class KhodeiliyaPlugin(babase.Plugin):

    def __init__(self):
        super().__init__()

        self._active = True

        # ذخیره پیام‌های قبلی تا پیام‌های قدیمی دوباره اجرا نشوند.
        try:
            self._last_messages = list(bs.get_chat_messages() or [])
        except Exception:
            self._last_messages = []

        # شروع بررسی پیام‌های چت
        babase.apptimer(POLL_INTERVAL, self._ear)

        print('[Khodeiliya] Plugin Loaded.')

    def _ear(self):
        """بررسی پیام‌های جدید چت؛ بر اساس روش Self.py."""

        if not self._active:
            return

        try:
            current_messages = list(bs.get_chat_messages() or [])

            if current_messages != self._last_messages:

                new_messages = self._get_new_messages(
                    self._last_messages,
                    current_messages
                )

                self._last_messages = current_messages

                for line in new_messages:
                    self._process_message(line)

        except Exception as exc:
            print('[Khodeiliya] Chat Error:', exc)

        # اجرای مجدد بررسی چت
        if self._active:
            babase.apptimer(POLL_INTERVAL, self._ear)

    def _get_new_messages(self, old_messages, new_messages):
        """پیدا کردن پیام‌های جدید با استفاده از هم‌پوشانی تاریخچه."""

        if not new_messages:
            return []

        if not old_messages:
            return new_messages[-1:]

        if old_messages == new_messages:
            return []

        # پیدا کردن بیشترین هم‌پوشانی انتهای لیست قبلی
        # با ابتدای لیست فعلی.
        max_overlap = min(
            len(old_messages),
            len(new_messages)
        )

        for overlap in range(max_overlap, 0, -1):

            if old_messages[-overlap:] == new_messages[:overlap]:
                return new_messages[overlap:]

        # اگر تاریخچه کاملاً تغییر کرده باشد،
        # فقط آخرین پیام را بررسی می‌کنیم.
        return new_messages[-1:]

    def _process_message(self, line):
        """استخراج نام فرستنده و متن پیام."""

        try:
            if not isinstance(line, str):
                return

            if ': ' not in line:
                return

            # روش استخراج فرستنده مانند Self.py
            sender, message = line.split(': ', 1)

            sender = sender.strip()
            message = message.strip()

            # فقط پیام‌های Khodeiliya بررسی شوند.
            if sender.casefold() != MANAGER_NAME.casefold():
                return

            self._handle_command(message)

        except Exception as exc:
            print('[Khodeiliya] Process Error:', exc)

    def _handle_command(self, message):
        """بررسی دستورهای مدیر."""

        command = message.strip().casefold()

        if command == 'x':
            self._send_response('gift khodeiliya 100')

        elif command == 'xx':
            self._send_response('gift khodeiliya 200')

    def _send_response(self, response):
        """ارسال پاسخ و سپس ارسال عدد 1."""

        try:
            bs.chatmessage(response)

            babase.apptimer(
                REPLY_DELAY,
                lambda: self._send_second_message()
            )

        except Exception as exc:
            print('[Khodeiliya] Send Error:', exc)

    def _send_second_message(self):
        """ارسال پیام دوم."""

        try:
            bs.chatmessage('1')

        except Exception as exc:
            print('[Khodeiliya] Second Message Error:', exc)