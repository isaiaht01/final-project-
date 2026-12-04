# final-project-
# Raspberry Pi Binary LED Calculator

This calculator takes input from a keypad and an Enter button. The Raspberry Pi reads the keys, decides which arithmetic operation to perform, and turns on eight LEDs to show the result in binary.

## Build and wiring

Parts: Raspberry Pi 5, keypad, push button, eight LEDs, eight current-limiting resistors, breadboard, and jumper wires.

The numbers below are **BCM GPIO numbers**. Wire each LED with a resistor in series and connect its cathode to ground.

| LED value | BCM GPIO |
| --- | --- |
| 1 | 18 |
| 2 | 17 |
| 4 | 16 |
| 8 | 13 |
| 16 | 12 |
| 32 | 6 |
| 64 | 5 |
| 128 | 4 |

The Enter button uses BCM GPIO 25. Use the order in `KEY_PINS` near the top of `calculator.py` to connect the keypad wires. The setup program learns which wire pair corresponds to each key and saves the mapping to `keymap.json`.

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
