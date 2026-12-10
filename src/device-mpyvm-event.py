from mpyvm_event import *

_emit = None


def report(*args):
    if not 1 <= len(args) <= 3:
        raise TypeError("report expects 1 to 3 arguments")
    code = args[0]
    value = args[1] if len(args) >= 2 else 0
    if type(code) not in (int, bool) or type(value) not in (int, bool):
        raise TypeError("report code and value must be integers")
    if not -(1 << 31) <= code < (1 << 31) or not -(1 << 31) <= value < (1 << 31):
        raise OverflowError("report integer does not fit in 32 bits")

    message = b""
    if len(args) == 3:
        message = args[2]
        if isinstance(message, str):
            message = bytes(message, "utf-8")
        elif not isinstance(message, bytes):
            raise TypeError("report message must be str or bytes")
    if _emit is None:
        return False
    if code == ERROR:
        return _emit("mpyVmError", "INSTALL_ERROR:" + str(int(value)))
    if code == INFO:
        # Match the firmware's char message[64], preserving whole UTF-8 characters.
        message = message.split(b"\0", 1)[0]
        end = min(len(message), 63)
        while end and end < len(message) and message[end] & 0xC0 == 0x80:
            end -= 1
        return _emit("mpyVmEvent", str(message[:end], "utf-8") or str(int(value)))
    # The firmware accepts the other report codes but does not forward them to Bot.
    return True
