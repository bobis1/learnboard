import board
import keypad
import digitalio
import audiobusio
import audiocore
import time
import rotaryio
import audiomixer
import usb_cdc

import usb_midi
import adafruit_midi
from adafruit_midi.note_off import NoteOff
from adafruit_midi.note_on import NoteOn
from adafruit_midi.pitch_bend import PitchBend

dac = audiobusio.I2SOut(bit_clock=board.GP26, word_select=board.GP27, data=board.GP28)
mixer = audiomixer.Mixer(voice_count=1, sample_rate=22050, channel_count=1, bits_per_sample=16, buffer_size=512)
dac.play(mixer)

rows = [board.GP0, board.GP1]
cols = [board.GP9, board.GP8, board.GP7, board.GP6, board.GP5, board.GP4, board.GP3, board.GP2]

try:
    wavef0 = open("pianoC", "rb")
    wavef1 = open("pianoD", "rb")
    wavef2 = open("pianoE", "rb")
    wavef3 = open("pianoF", "rb")
    wavef4 = open("pianoG", "rb")
    wavef5 = open("pianoA", "rb")
    wavef6 = open("pianoB", "rb")
    wavef7 = open("pianoC1", "rb")

    wav0 = audiocore.WaveFile(wavef0)
    wav1 = audiocore.WaveFile(wavef1)
    wav2 = audiocore.WaveFile(wavef2)
    wav3 = audiocore.WaveFile(wavef3)
    wav4 = audiocore.WaveFile(wavef4)
    wav5 = audiocore.WaveFile(wavef5)
    wav6 = audiocore.WaveFile(wavef6)
    wav7 = audiocore.WaveFile(wavef7)
    AUDIO_READY = True
except OSError as e:
    print("WAV files not found, running in button/LED test mode:", e)
    AUDIO_READY = False

SW1 = 9
SW2 = 10
SW3 = 11
SW4 = 12
SW5 = 13
SW6 = 14
SW7 = 15
SW8 = 16
SW9 = 17
SW10 = 18
SW11 = 19
SW12 = 20
SW13 = 21
SW14 = 22
SW15 = 23
SW16 = 24

iswav0Playing = False
iswav1Playing = False
iswav2Playing = False
iswav3Playing = False
iswav4Playing = False
iswav5Playing = False
iswav6Playing = False
iswav7Playing = False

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

nextKeys = []
nextKeyTimes = []

encoder = rotaryio.IncrementalEncoder(board.GP20, board.GP21)
enc_pos = encoder.position
volume = 0.5

Freeplay = True
ticks = 20.0
currentTime = time.monotonic()
playingTime = 0.2

startTimes = {k: time.monotonic() for k in range(9, 25)}
nWav0 = nWav1 = nWav2 = nWav3 = nWav4 = nWav5 = nWav6 = nWav7 = 0.0

KeyGroups = [
    [2, 3, 0],   
    [0, 1, 1],    
    [4, 7, 2],   
    [5, 6, 3],    
    [10, 11, 4],  
    [9, 8, 5],    
    [12, 13, 6],  
    [14, 15, 7],  
]

KeyGroupsToLED = {
    1: 0,
    2: 1,
    3: 2,
    4: 3,
    5: 4,
    6: 5,
    7: 6,
    8: 7
}

matrix = keypad.KeyMatrix(row_pins=rows, column_pins=cols, columns_to_anodes=False)

led_off_times = [0.0] * 10
last_activated_led = 0

L[9].value = True

last_12_13_time = -10.0
held_12_13 = set()

while True:
    currentTime = time.monotonic()
    position = encoder.position

    if position != enc_pos:
        enc_pos = position
        volume = position / 20.0
        volume = max(0.0, min(1.0, volume))
        mixer.voice[0].level = volume

    if usb_cdc.console.in_waiting > 1:
        raw_data = usb_cdc.console.readline()
        line = str(raw_data, "utf-8").strip()
        if line.startswith("V"):
            try:
                new_vol = float(line[1:]) / 100
                mixer.voice[0].level = new_vol
            except ValueError:
                pass
        if line.startswith("F"):
            try:
                Freeplay = bool(int(line[1:]))
            except ValueError:
                pass
        if line.startswith("K"):
            try:
                keyGroup = int(line[1:])
                L[KeyGroupsToLED[keyGroup]].value = True
            except (ValueError, KeyError):
                pass
        if line.startswith("T"):
            try:
                duration = float(line[1:])
                nextKeyTimes.append(duration + currentTime)
            except ValueError:
                pass

    if not Freeplay:
        for idx in range(len(L)):
            if led_off_times[idx] != 0 and currentTime >= led_off_times[idx]:
                L[idx].value = False
                led_off_times[idx] = 0

    pressed_keys = set()
    event = matrix.events.get()
    if event:
        if event.pressed:
            pressed_keys.add(event.key_number)
            if event.key_number in (12, 13):
                held_12_13.add(event.key_number)
                last_12_13_time = time.monotonic()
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

    now = time.monotonic()
    if (
        12 in pressed_keys
        or 13 in pressed_keys
        or len(held_12_13) > 0
        or (now - last_12_13_time < 0.4)
        or (0 in pressed_keys and 8 in pressed_keys)
    ):
        pressed_keys.discard(0)
        pressed_keys.discard(8)

    for key_num in pressed_keys:
        k = key_num + 9
        print("Raw key:", key_num, "Mapped SW key:", k)

        if Freeplay:
            if key_num == 2:
                if not iswav0Playing:
                    L[5].value = True
                    startTimes[9] = currentTime
                    iswav0Playing = True
                    nWav0 = currentTime
            elif key_num == 0:
                if not iswav1Playing:
                    L[0].value = True
                    startTimes[10] = currentTime
                    iswav1Playing = True
                    nWav1 = currentTime
            elif key_num == 4:
                if not iswav2Playing:
                    L[6].value = True
                    startTimes[11] = currentTime
                    iswav2Playing = True
                    nWav2 = currentTime
            elif key_num == 5:
                if not iswav3Playing:
                    L[1].value = True
                    startTimes[12] = currentTime
                    iswav3Playing = True
                    nWav3 = currentTime
            elif key_num == 10:
                if not iswav4Playing:
                    L[7].value = True
                    startTimes[13] = currentTime
                    iswav4Playing = True
                    nWav4 = currentTime
            elif key_num == 9:
                if not iswav5Playing:
                    L[2].value = True
                    startTimes[14] = currentTime
                    iswav5Playing = True
                    nWav5 = currentTime
            elif key_num == 12:
                if not iswav6Playing:
                    L[8].value = True
                    startTimes[15] = currentTime
                    iswav6Playing = True
                    nWav6 = currentTime
            elif key_num == 14:
                if not iswav7Playing:
                    L[3].value = True
                    startTimes[16] = currentTime
                    iswav7Playing = True
                    nWav7 = currentTime

            elif key_num == 3:
                startTimes[17] = currentTime
                dt = max(0.001, startTimes[17] - startTimes[9])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav0)
                L[5].value = True
                iswav0Playing = True
                nWav0 = currentTime
            elif key_num == 1:
                startTimes[18] = currentTime
                dt = max(0.001, startTimes[18] - startTimes[10])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav1)
                L[0].value = True
                iswav1Playing = True
                nWav1 = currentTime
            elif key_num == 7:
                startTimes[19] = currentTime
                dt = max(0.001, startTimes[19] - startTimes[11])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav2)
                L[6].value = True
                iswav2Playing = True
                nWav2 = currentTime
            elif key_num == 6:
                startTimes[20] = currentTime
                dt = max(0.001, startTimes[20] - startTimes[12])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav3)
                L[1].value = True
                iswav3Playing = True
                nWav3 = currentTime
            elif key_num == 11:
                startTimes[21] = currentTime
                dt = max(0.001, startTimes[21] - startTimes[13])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav4)
                L[7].value = True
                iswav4Playing = True
                nWav4 = currentTime
            elif key_num == 8:
                startTimes[22] = currentTime
                dt = max(0.001, startTimes[22] - startTimes[14])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav5)
                L[2].value = True
                iswav5Playing = True
                nWav5 = currentTime
            elif key_num == 13:
                startTimes[23] = currentTime
                dt = max(0.001, startTimes[23] - startTimes[15])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav6)
                L[8].value = True
                iswav6Playing = True
                nWav6 = currentTime
            elif key_num == 15:
                startTimes[24] = currentTime
                dt = max(0.001, startTimes[24] - startTimes[16])
                VelVolum = min(1.0, max(0.0, volume / dt))
                mixer.voice[0].level = VelVolum
                if AUDIO_READY:
                    mixer.voice[0].play(wav7)
                L[3].value = True
                iswav7Playing = True
                nWav7 = currentTime

    if iswav0Playing and (currentTime - nWav0 >= playingTime):
        mixer.voice[0].stop()
        L[5].value = False
        iswav0Playing = False
    if iswav1Playing and (currentTime - nWav1 >= playingTime):
        mixer.voice[0].stop()
        L[0].value = False
        iswav1Playing = False
    if iswav2Playing and (currentTime - nWav2 >= playingTime):
        mixer.voice[0].stop()
        L[6].value = False
        iswav2Playing = False
    if iswav3Playing and (currentTime - nWav3 >= playingTime):
        mixer.voice[0].stop()
        L[1].value = False
        iswav3Playing = False
    if iswav4Playing and (currentTime - nWav4 >= playingTime):
        mixer.voice[0].stop()
        L[7].value = False
        iswav4Playing = False
    if iswav5Playing and (currentTime - nWav5 >= playingTime):
        mixer.voice[0].stop()
        L[2].value = False
        iswav5Playing = False
    if iswav6Playing and (currentTime - nWav6 >= playingTime):
        mixer.voice[0].stop()
        L[8].value = False
        iswav6Playing = False
    if iswav7Playing and (currentTime - nWav7 >= playingTime):
        mixer.voice[0].stop()
        L[3].value = False
        iswav7Playing = False
