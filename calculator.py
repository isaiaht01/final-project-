#!/usr/bin/env python3
"""
Binary LED Calculator - Raspberry Pi 5

FIRST RUN (once):   python3 calculator.py --setup
    Learns which keypad wire pair belongs to each key.
    Saves the result to keymap.json.

NORMAL RUN:         python3 calculator.py

Keys:
    0-9          digits
    *            add            * *   multiply
    #            subtract       # #   divide (whole numbers)
    ENTER BUTTON (GPIO 25) = calculate. With nothing to calculate, it clears.
"""

import json
import os
import sys
from time import sleep

from gpiozero import LED, Button, Device

# ---------------- Pins ----------------
# If you changed LED_PINS after the LED test, keep YOUR corrected list here.
LED_PINS = [18, 17, 16, 13, 12, 6, 5, 4]       # bit 1 (value 1) ... bit 8 (value 128)
KEY_PINS = [20, 21, 22, 23, 24, 26, 27]        # all 7 keypad wires, order does not matter
ENTER_PIN = 25

# False = button connects GPIO 25 to GND (most common)
# True  = button connects GPIO 25 to 3.3V
BUTTON_TO_3V3 = False

MAX_VALUE = 255

KEYS_TO_LEARN = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
MAP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keymap.json")

# ---------------- Keypad scanning (works with any wire order) ----------------
_pins = {}


def init_key_pins():
    for n in KEY_PINS:
        p = Device.pin_factory.pin(n)
        p.function = "input"
        p.pull = "down"
        _pins[n] = p


def read_pair():
    """Return the (pinA, pinB) pair currently connected by a key press, or None.
    Only one pin is driven at a time and the rest are inputs, so nothing can short."""
    for a in KEY_PINS:
        _pins[a].function = "output"
        _pins[a].state = 1
        sleep(0.0005)
        hit = None
        for b in KEY_PINS:
            if b != a and _pins[b].state:
                hit = b
                break
        _pins[a].function = "input"
        _pins[a].pull = "down"
        if hit is not None:
            return tuple(sorted((a, hit)))
    return None


def is_released(needed=5):
    """True only after `needed` empty scans in a row (ignores contact bounce)."""
    for _ in range(needed):
        if read_pair() is not None:
            return False
    return True


def wait_for_release():
    while not is_released():
        sleep(0.01)
    sleep(0.03)


# ---------------- Setup / calibration ----------------
def setup():
    init_key_pins()
    print("=== KEYPAD SETUP ===")
    print("Do not touch any key yet...")
    sleep(1)
    if read_pair() is not None:
        print("A key pair already reads as connected with nothing pressed.")
        print("Check for a wire touching/shorted on the breadboard, then rerun.")
        return

    learned = {}  # "a-b" -> key
    for key in KEYS_TO_LEARN:
        while True:
            print(f"Press and HOLD the key  [ {key} ]  ...")
            pair = None
            while pair is None:
                pair = read_pair()
                sleep(0.01)
            if not all(read_pair() == pair for _ in range(5)):
                continue
            name = f"{pair[0]}-{pair[1]}"
            if name in learned:
                print(f"  Pins {name} were already used for '{learned[name]}'. Try again.")
                wait_for_release()
                continue
            learned[name] = key
            print(f"  Got it: pins {name} = '{key}'")
            wait_for_release()
            break

    with open(MAP_FILE, "w") as f:
        json.dump({"keys": learned}, f, indent=2)
    print(f"\nSaved to {MAP_FILE}. Now run:  python3 calculator.py")


# ---------------- LED display ----------------
leds = []


def show_binary(n):
    for i, led in enumerate(leds):
        led.value = (n >> i) & 1


def flash_error(times=3):
    for _ in range(times):
        show_binary(255)
        sleep(0.2)
        show_binary(0)
        sleep(0.2)


def led_self_test():
    """Light each LED one at a time so you can confirm the wiring."""
    for i in range(8):
        show_binary(1 << i)
        sleep(0.12)
    show_binary(0)


# ---------------- Calculator ----------------
def calculate(a, op, b):
    if op == "*":
        return a + b
    if op == "#":
        return a - b
    if op == "**":
        return a * b
    if op == "##":
        return None if b == 0 else a // b
    return None


def main():
    if not os.path.exists(MAP_FILE):
        print("No keymap.json found. Run:  python3 calculator.py --setup")
        return
    with open(MAP_FILE) as f:
        cfg = json.load(f)
    keymap = {tuple(int(x) for x in k.split("-")): v for k, v in cfg["keys"].items()}

    leds.extend(LED(p) for p in LED_PINS)
    init_key_pins()

    # Enter button: the callback only sets a flag; the main loop does the work.
    enter_requested = {"flag": False}
    enter_btn = Button(ENTER_PIN, pull_up=not BUTTON_TO_3V3, bounce_time=0.05)

    def on_enter_pressed():
        enter_requested["flag"] = True

    enter_btn.when_pressed = on_enter_pressed

    first, second, op = "", "", None
    fresh = False   # True right after a result is shown

    def clear():
        nonlocal first, second, op, fresh
        first, second, op, fresh = "", "", None, False
        show_binary(0)

    def do_enter():
        nonlocal first, second, op, fresh
        if op and first and second:
            result = calculate(int(first), op, int(second))
            if result is None or result < 0 or result > MAX_VALUE:
                print("Error (divide by zero, negative, or over 255)")
                flash_error()
                clear()
            else:
                print(f"{first} {op} {second} = {result}  ({result:08b})")
                show_binary(result)
                first, second, op, fresh = str(result), "", None, True
        else:
            clear()
            print("Cleared")

    led_self_test()
    show_binary(0)
    print("Calculator ready. Press the Enter button (GPIO 25) to calculate. Ctrl+C to quit.")

    try:
        while True:
            # ----- Enter button -----
            if enter_requested["flag"]:
                enter_requested["flag"] = False
                do_enter()

            # ----- Keypad -----
            pair = read_pair()
            if pair is None:
                sleep(0.01)
                continue

            key = keymap.get(pair)
            wait_for_release()
            if key is None:
                print(f"Unmapped pins {pair}, rerun with --setup")
                continue

            # ----- digits -----
            if key.isdigit():
                if fresh and not op:
                    first, fresh = "", False
                target = second if op else first
                new = target + key
                if int(new) <= MAX_VALUE:
                    if op:
                        second = new
                    else:
                        first = new
                    show_binary(int(new))
                    print(f"Typing: {new}")
                else:
                    print("Number can't be over 255")

            # ----- operators (* or #) -----
            else:
                if op and not second and op == key:
                    op = key * 2            # second press of same key
                    print(f"Operator: {'multiply' if op == '**' else 'divide'}")
                elif first and not op:
                    op = key
                    fresh = False
                    print(f"Operator: {'add' if op == '*' else 'subtract'}")

    except KeyboardInterrupt:
        pass
    finally:
        show_binary(0)
        print("\nGoodbye")


if __name__ == "__main__":
    if "--setup" in sys.argv:
        setup()
    else:
        main()




