# final-project-
# Raspberry Pi Binary LED Calculator

This calculator takes input from a keypad and an Enter button. The Raspberry Pi reads the keys, decides which arithmetic operation to perform, and turns on eight LEDs to show the result in binary.

### Keypad and Enter button

Connect the seven keypad wires to BCM GPIO **20, 21, 22, 23, 24, 26, and 27**, one wire per GPIO. The order can vary because `python3 calculator.py --setup` learns which pair of pins corresponds to each key. Run setup again if you move any keypad wire.

Connect the Enter push button between **BCM GPIO 25** and **GND**. The code uses an internal pull-up because `BUTTON_TO_3V3` is set to `False`.

| Connection | BCM GPIO | Physical header pin |
| --- | --- | --- |
| Keypad | 20 | 38 |
| Keypad | 21 | 40 |
| Keypad | 22 | 15 |
| Keypad | 23 | 16 |
| Keypad | 24 | 18 |
| Keypad | 26 | 37 |
| Keypad | 27 | 13 |
| Enter button | 25 | 22 |
| Enter ground | GND | 39 |
## Install and run

On the Raspberry Pi, install the Python GPIO library if needed, then clone the repository and run keypad setup.

```bash
sudo apt install python3-gpiozero
git clone https://github.com/isaiaht01/final-project-.git
cd final-project-
python3 calculator.py --setup
```

Follow the keypad prompts. After setup, start the calculator with:

```bash
python3 calculator.py
```

## How to use it

| Key | Action |
| --- | --- |
| `0`–`9` | Enter a number |
| `*` | Add |
| `**` | Multiply |
| `#` | Subtract |
| `##` | Divide using whole numbers |
| Enter button | Calculate, or clear when there is no calculation pending |

**Try it during the demo:** Press `5`, `*`, `3`, then the Enter button. The result is `8`, so only the LED worth `8` should light up. Then try `2`, `*`, `3`, and Enter. The LEDs worth `1` and `4` should light up because `1 + 4 = 5`.

## Program flow

```mermaid
flowchart TD
    A["Load keypad mapping and initialize GPIO"] --> B["Read keypad and Enter button"]
    B --> C{"Which input was pressed?"}
    C -->|Digit| D["Update the current number and show it on the LEDs"]
    C -->|Operator| E["Store or update the operation"]
    C -->|Enter| F{"Ready to calculate?"}
    F -->|Yes| G["Calculate and display the result in binary"]
    F -->|No| H["Clear the calculator"]
    D --> B
    E --> B
    G --> B
    H --> B
```

The program keeps track of the numbers and the selected operator as keys are pressed. When Enter is pressed with a calculation ready, it performs the operation and uses GPIO outputs to light the LEDs for the result.
