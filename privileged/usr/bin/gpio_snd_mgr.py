#!/usr/bin/python3
from gpiozero import Button
from signal import pause
import os

btn_dn = Button(21)
btn_up = Button(20)

def when_pressed_down():
    os.system("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-")

def when_pressed_up():
    os.system("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+")

btn_dn.when_pressed = when_pressed_down
btn_up.when_pressed = when_pressed_up

pause()
