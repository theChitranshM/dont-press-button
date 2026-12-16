# case

116 x 112 x 66 mm, five parts, one plate. PLA, 0.2 mm layers, no supports intended. modelled and checked in software, not printed yet.

| file | colour | prints |
|---|---|---|
| `dpb_shell_black.stl` | black | upside down, deck on the bed |
| `dpb_base_black.stl` | black | flat |
| `dpb_cup_yellow.stl` | yellow | switch plate on the bed |
| `dpb_cap_red.stl` | red | top face on the bed. this is the button |
| `dpb_flag_yellow.stl` | yellow | flat, NO. facing up |

`dont-press-button_plate.3mf` is all five, already laid out. one colour also works.

## print the fit test first (about 15 minutes)

`fit-test_plate.3mf` is four small pieces for the four things that vary between sellers:

1. **square plate**: your switch should click into it and stay.
2. **three posts** (1, 2, 3 dots): push each onto the switch stem. you want snug, pulls off with fingers. 2 dots is what the cap uses. if 1 or 3 is better, change `MX_CROSS_W` in `source/case.py` (1.25 / 1.35 / 1.45) and rerun it.
3. **window block**: the SG90 slides through, its ears stop on the face.
4. **tray**: the OLED drops in glass down, and the lit part of the screen is inside the window.

## put it together

1. base: ESP32 into the four corners, chips down, pins up, usb toward the left edge. mini breadboard sticks into the outline at the front. servo through the tower from the front, ears against it (M2 screws, or tape), shaft toward the back edge.
2. shell: OLED into the corners behind the window, a bit of tape over it. buzzer taped by the slots on the right.
3. switch into the cup, wires on its legs, cup into the hole in the top from above, wires down.
4. connect everything as in the main README. test it now, before it's closed.
5. lower the shell over the base until it clicks.
6. cap onto the switch stem.
7. power it (the servo goes to its hiding position), push the horn onto the shaft pointing left as you face the front, so it lies flat behind the case. screw it on, then press the sign's pocket onto the horn (tape or glue). fine tune with `<` `>` `,` `.` over serial.

## where the numbers come from

every dimension of a bought part is a named constant at the top of `source/case.py`, tagged as datasheet, typical seller size, or estimate. the estimates that matter most: the switch stem height, the OLED's screen offset on its board, and the servo horn's shape.
