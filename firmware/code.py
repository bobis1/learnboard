import board
import keypad
import digitalio
import time
import rotaryio
import usb_cdc
import usb_midi
import adafruit_midi
from adafruit_midi.note_off import NoteOff
from adafruit_midi.note_on import NoteOn

midi = adafruit_midi.MIDI(midi_out=usb_midi.ports[1], out_channel=0)

rows = [board.GP0, board.GP1]
cols = [board.GP9, board.GP8, board.GP7, board.GP6, board.GP5, board.GP4, board.GP3, board.GP2]

L = [
    digitalio.DigitalInOut(board.GP10),
    digitalio.DigitalInOut(board.GP11),
    digitalio.DigitalInOut(board.GP12),
    digitalio.DigitalInOut(board.GP13),
    digitalio.DigitalInOut(board.GP14),
    digitalio.DigitalInOut(board.GP15),
    digitalio.DigitalInOut(board.GP16),
    digitalio.DigitalInOut(board.GP17),
    digitalio.DigitalInOut(board.GP18),
    digitalio.DigitalInOut(board.GP19),
]
for led in L:
    led.direction = digitalio.Direction.OUTPUT

encoder = rotaryio.IncrementalEncoder(board.GP20, board.GP21)
enc_pos = encoder.position
volume = 0.7

Freeplay = True
playingTime = 0.4
startTimes = {k: time.monotonic() for k in range(9, 25)}

NOTE_MAP = {
    3:  (60, 5, 9),   # C4
    1:  (62, 0, 10),  # D4
    7:  (64, 6, 11),  # E4
    6:  (65, 1, 12),  # F4
    11: (67, 7, 13),  # G4
    8:  (69, 2, 14),  # A4
    13: (71, 8, 15),  # B4
    15: (72, 3, 16),  # C5
}

TOP_KEY_MAP = {
    2:  (5, 9),
    0:  (0, 10),
    4:  (6, 11),
    5:  (1, 12),
    10: (7, 13),
    9:  (2, 14),
    12: (8, 15),
    14: (3, 16),
}

active_notes = {}  

matrix = keypad.KeyMatrix(row_pins=rows, column_pins=cols, columns_to_anodes=False)
L[9].value = True

last_12_13_time = -10.0
held_12_13 = set()

while True:
    currentTime = time.monotonic()
    position = encoder.position

    if position != enc_pos:
        enc_pos = position
        volume = max(0.1, min(1.0, position / 20.0))

    pressed_keys = set()
    event = matrix.events.get()
    if event:
        if event.pressed:
            pressed_keys.add(event.key_number)
            if event.key_number in (12, 13):
                held_12_13.add(event.key_number)
                last_12_13_time = currentTime
            if event.key_number in (0, 8, 12, 13):
                window_end = time.monotonic() + 0.030
                while time.monotonic() < window_end:
                    extra = matrix.events.get()
                    if extra:
                        if extra.pressed:
                            pressed_keys.add(extra.key_number)
                            if extra.key_number in (12, 13):
                                held_12_13.add(extra.key_number)
                                last_12_13_time = time.monotonic()
                        elif extra.released and extra.key_number in (12, 13):
                            held_12_13.discard(extra.key_number)
                            last_12_13_time = time.monotonic()
            else:
                while True:
                    extra = matrix.events.get()
                    if not extra:
                        break
                    if extra.pressed:
                        pressed_keys.add(extra.key_number)
                        if extra.key_number in (12, 13):
                            held_12_13.add(extra.key_number)
                            last_12_13_time = time.monotonic()
                    elif extra.released and extra.key_number in (12, 13):
                        held_12_13.discard(extra.key_number)
                        last_12_13_time = time.monotonic()
        elif event.released and event.key_number in (12, 13):
            held_12_13.discard(event.key_number)
            last_12_13_time = time.monotonic()

    if (
        12 in pressed_keys
        or 13 in pressed_keys
        or len(held_12_13) > 0
        or (currentTime - last_12_13_time < 0.4)
        or (0 in pressed_keys and 8 in pressed_keys)
    ):
        pressed_keys.discard(0)
        pressed_keys.discard(8)

    for key_num in pressed_keys:
        print("Raw key:", key_num, "Mapped SW key:", key_num + 9)
        if key_num in TOP_KEY_MAP:
            led_idx, start_idx = TOP_KEY_MAP[key_num]
            L[led_idx].value = True
            startTimes[start_idx] = currentTime
        elif key_num in NOTE_MAP:
            midi_note, led_idx, top_idx = NOTE_MAP[key_num]
            dt = max(0.01, currentTime - startTimes[top_idx])
            velocity = int(min(127, max(40, (volume / dt) * 40)))
            midi.send(NoteOn(midi_note, velocity))
            L[led_idx].value = True
            active_notes[key_num] = (midi_note, led_idx, currentTime + playingTime)

    for k in list(active_notes.keys()):
        midi_note, led_idx, off_time = active_notes[k]
        if currentTime >= off_time:
            midi.send(NoteOff(midi_note, 0))
            L[led_idx].value = False
            del active_notes[k]
