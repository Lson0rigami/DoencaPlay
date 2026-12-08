"""Linux virtual gamepad. Only predefined gamepad events can be injected."""
from .protocol import LIMITS


class VirtualGamepad:
    def __init__(self, slot):
        from evdev import UInput, AbsInfo, ecodes as e
        self.e = e
        self.keys = [e.BTN_SOUTH, e.BTN_EAST, e.BTN_WEST, e.BTN_NORTH,
                     e.BTN_TL, e.BTN_TR, e.BTN_SELECT, e.BTN_START, e.BTN_MODE,
                     e.BTN_THUMBL, e.BTN_THUMBR]
        self.axes = [e.ABS_X, e.ABS_Y, e.ABS_RX, e.ABS_RY, e.ABS_Z, e.ABS_RZ,
                     e.ABS_HAT0X, e.ABS_HAT0Y]
        caps = {e.EV_KEY: self.keys, e.EV_ABS: [
            (code, AbsInfo(0, lo, hi, 0, 0, 0))
            for code, (lo, hi) in zip(self.axes, LIMITS)]}
        self.device = UInput(caps, name=f'Doencaplay Gamepad {slot}', bustype=e.BUS_USB,
                             vendor=0x1209, product=0x0001, version=1,
                             phys=f'doencaplay/gamepad{slot}')
        self.previous = (0, (0,) * 8)

    def apply(self, buttons, axes):
        old_buttons, old_axes = self.previous
        for i, key in enumerate(self.keys):
            if (buttons ^ old_buttons) & (1 << i):
                self.device.write(self.e.EV_KEY, key, int(bool(buttons & (1 << i))))
        for code, old, new in zip(self.axes, old_axes, axes):
            if old != new:
                self.device.write(self.e.EV_ABS, code, new)
        self.device.syn()
        self.previous = (buttons, axes)

    def close(self):
        try:
            self.apply(0, (0,) * 8)
        finally:
            self.device.close()
