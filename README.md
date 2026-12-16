<div align="center">

# don't press button

gift 3 of the 24 i'm building for myself

**it has one rule and i wrote it.**

<img src="media/case-idle.png" width="360" alt="black case with a big red button and a small screen that says do not press the button"> <img src="media/case-pressed.png" width="360" alt="the same case with a yellow sign that says NO. raised behind it">

*renders of the case. left: minding its business. right: you.*

</div>

## what it does

| you | it |
|---|---|
| nothing | a new warning every 4.5s, a soft tick, and the sign peeks at you |
| press it | **I SAID DON'T PRESS.** alarm, sign slams up |
| press it again | **why did you do that.** sad whine, sign wags, then: ok fine. press it again. |
| press it a third time | no. find out |

## the kit

| part | exactly what |
|---|---|
| board | ESP32 devkit, ESP-WROOM-32, 30 pin (i used ELEGOO's usb-c one) |
| screen | 0.96" OLED, SSD1306, I2C, 128x64, 4 pins |
| button | any MX style keyboard switch. blue, obviously. it has to click |
| servo | SG90 |
| buzzer | a **passive** buzzer module (there's one in the 37-in-1 sensor kits) |
| wiring | dupont jumpers + one 170 point mini breadboard |
| power | a usb cable that carries **data** |
| case | PLA, about 100 g. [files here](case/). optional, it works as a pile of wires |

no soldering.

## what's actually tested

- **tested:** the firmware compiles (both sketches), and the case model passes its own checks for collisions, button travel and the sign's swing.
- **not tested yet:** the firmware running on the board, the wiring below on real parts, and the case in plastic (never printed). this section gets shorter as i build mine.

## build it

### 1. wire it

unplugged, with dupont wires. one row of the mini breadboard is your GND: run one wire from the board's GND into it, and take every GND below from that row.

| part | its pin | goes to |
|---|---|---|
| screen | VCC | 3V3 |
| | GND | GND row |
| | SDA | D21 |
| | SCL | D22 |
| switch | one leg | D27 |
| | other leg | GND row |
| buzzer | S / signal | D25 |
| | - | GND row |
| servo | orange (signal) | D13 |
| | red (power) | VIN (5V from usb) |
| | brown (ground) | GND row |

read the labels on your screen before you connect it. some have VCC and GND swapped, and that kills them.

the switch has two metal legs. push a female dupont onto each and tape them so they stay.

### 2. put the bad idea in (2 minutes)

plug the board into your computer, then:

```bash
git clone https://github.com/theChitranshM/dont-press-button.git
```

```bash
./dont-press-button/flash.sh
```

it finds the board, gets the flashing tool if you don't have it, and installs the prebuilt firmware. mac and linux, needs python 3.

the screen says *do not press the button*. **that's the whole build.** you know what to do, and you know not to.

### 3. put it in a body

print files, a 15 minute fit test and assembly steps are in [`case/`](case/).

## make it yours

- **the code** is [`firmware/dont-press-button/dont-press-button.ino`](firmware/dont-press-button/dont-press-button.ino). the warnings are a list called `IDLE`. 10 characters fit on a line, 4 lines on the screen.
- **pins** are in `board.h`.
- **to upload:** Arduino IDE, `esp32` boards package by Espressif (built on 3.3.12), library `LovyanGFX`, board `ESP32 Dev Module`.
- **serial at 115200:** `p` presses it for you (coward), `r` resets the press count, `<` `>` move where the sign hides, `,` `.` move where it stops when it's up. both are saved.

## when it doesn't

- **no board found** · different cable. it's the cable
- **black screen** · flash `firmware/hwtest/` and open serial: it tells you if the screen answers, shows the button, sweeps the servo and chirps the buzzer every 3s
- **it restarts when the sign moves** · the servo is pulling too much from your usb port. try a wall charger
- **the sign goes the wrong way** · use `<` `>` `,` `.` over serial, or put the horn on a different tooth
- **you pressed it** · yeah

---

by [chitransh](https://github.com/theChitranshM). code is MIT.
