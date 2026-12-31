---
title: "Learnboard-build"
author: "Bobis"
description: "a midi keyboard that has the keys light up when you play them"
created_at: "2026-04-2"
---

# September 2: Sodered some of the basic components.

This devlog I worked on trying to soder all the components onto the pcb. This is my first time sodering so it did not go the best. I partially burnt one of the key switches, oops. ![BurntKeyswitch](JournalPictures/32859.jpg). The resistors were very messy as well with the the footprint being too small to actually fit the resistor properly. The other than this I feel like my sodering on the raspberry pi pico was good enough that ![rpPico](JournalPictures/32863.jpg). Overall, this is not too bad. I really need to be more efficient in my time though.

-Recording links
https://lapse.hackclub.com/timelapse/0V47lkOwijM5
https://lapse.hackclub.com/timelapse/Xaw-gElLUrd_
https://lapse.hackclub.com/timelapse/J6UoXvX0RNCo
https://lapse.hackclub.com/timelapse/zv9pdq6mI1ch
https://lapse.hackclub.com/timelapse/Xwd5ic2uPJUL

**Total time spent: 1.56 hours**


# Nov 7: Messed up the buttons but I got the pcb assembly done.

Uhh, I found out about an incredibly embarrising mistake. I forgot how buttons are supposed to work. I forgot that when a keyswitch goes down the extra space of the button has to go somewhere. I also soldered the buttons down in a slightly different orintation that I intened. I plan on having what is basically a normal keycap on one side and a bar to hold the 2 down. I also got alot of the diodes soldered onto the keyboard. I also found a very sily mistake, Some of my footprints are overlapping each other. Electically, it doesn't matter that much since they would be connected anyways however physically, it does matter alot. But also the PCB assembly is done, I am pretty happy about that. I need to make the bottom case taller to account for the fact that I do not own one of those  fancy flush cut wire clippers. I also need to chagne the firmware to account for the fact that the footprint that I chose for the PC150 does not fit properly. I should still be fine it is just that it will basically be a macropad but through the webui thing I should be able to do it. I also noticed an error with the way I originally designed the PCB. One of the footprints for the keyswitch and one for the diode were mashed together in something kinda annoying. ![meldedFootprints](JournalPictures/brokenFootprints.png). It is mostly fine I think just because those are supposed to be connected anyways. I need to get the linkage bar thing working next. The next steps are mostly CAD.

-Recording Links
https://lapse.hackclub.com/timelapse/sZxf5_8vFWl5
https://lapse.hackclub.com/timelapse/Arb5aq1DIcCP
https://lapse.hackclub.com/timelapse/HOAYPzRP_kXY
https://lapse.hackclub.com/timelapse/R-7RvlI27MGb

**Total Time Spent: 0.88 hours** 


# Nov 23: Testing and Bodging
At first I thought that there might be an issue with how I soldered some of the switches. That was part of the issue. I also found out that I connected some of the traces incorrectly to the diodes. 
I forgot to record about 1 hour of me debugging the firmware further and soldering on the PC1500 chip and bodging  wires onto the PCB. I went through with an AI to see any logic errors that I would not have noticed. Now when I hit a key there is a Raw key output when I hit a key. I found out that on SW1 and SW9 there was a short where the button was not routed through a diode but instead there was a wire there. I also managed improve the keys for the learnboard so that the keys have a keyboard switch part along side a bar to link them together. I also found out that the way I mapped my keys was completely wrong. I will figure out what the actual key pairs are. I will also have to find a way to have smaller audio files on the board itself. ![Bodged Learnboard PCB pluggedin](JournalPictures/Photos-1-001/2026-11-24_pcb-plugged-in-testing-with-multiple-lights.jpg). The firmware wasn't really working properly causing the  I think that I want to use proceeedurally generated chip music. It would be incredibly interesting.


NOTE ABOUT TIME: I spent like an hour without recording it just subtract 1 hour if that doesn't work out.
**Total Time spent: 2.5833 hours**

-Recording Links
https://lapse.hackclub.com/timelapse/lLlq9djmOrmk
https://lapse.hackclub.com/timelapse/hyj1gHSd5-NU
https://lapse.hackclub.com/timelapse/4BCUUQA60GxU
https://lapse.hackclub.com/timelapse/WORHV82KfiZ2


# Nov 30: SW14+13 done

One of the switches was registering 2 extra inputs. SW13 and SW14 were both registering 0 and 8. I did abunch of continuty testing with all of the diodes compared to the pins of the raspberry pi to check if there was a short between that and the colums. That was dumb on third thought. I ended up trying to use AI to help debug. I went in alot of circles with that. It was not the best idea. However, I did end up testing all of the diodes to make sure that all of the diodes were the correct way and the diodes were not broken. I also ended up replacing many of the smaller ones to use larger ones instead ![Large diode badly soldered above the switch row](JournalPictures/Photos-1-001/2026-12-30_pcb-bodged-diode-near-encoder-closeup.jpg). As you can probably tell. This project is going down in all of the wronb ways and I hate it. My next steps wil be to get it working on a MIDI controller. I am not sure if the functionality do the original learnboard thing will work considering there are two pairs of buttons that seem to be broken.


**Total Time spent: 1.95 hours**
-Recording Links
https://lapse.hackclub.com/timelapse/ksWjMk2cVqb_
https://lapse.hackclub.com/timelapse/RvV8EjFLChDN


# Dec 20: Got the MIDI part working

Ok so I tested out the actual MIDI part of the keyboard and it kinda worked. SW9 and SW13 were having issues as usual. I really am not completely sure how Im going to solve it. I still have my doubts about how all of this is going to end up working. The current case will have to change for sure though. I need to make the openings much larger than what they are currently. Later, I didn't finish this devlog before I got the cad for the new top case done. It is done now. I am currently printing the bottom part of it. I need to now adjust the firmware to allow me to light the keys up at specific times. The problem is that the buttons are not the most consistent with when the activate. ![INSERT PICTURE OF TOP CASE](JournalPictures/topOnshape.png)

I forgot to lapse this part. so just don't count the time here ig.

**Total Time spent: 0 hours**

# Dec 26: Got the build.
There were several changes that needed to happen with the case. I positioned the opening in the wrong place because I forgot I used the header pins and the usb port ended up being mispositioned. Before that I tried to solder heading pins before deciding to just change the case  I also found out that one of the keys still doesn't really work. I also needed to increase the hight of the bottom case. The top needs to be abit higher. I could not figure out why one of the switch pairs does not work. I also think I wired the potentiometer wrong. If I make a V2 of this I will have to properly design this first(I have a suspicion it is an issue with grounding/I probably accidencally cut a trace that I couldn't notice or something). The top for the rotary encoder also needed to be taller. Here is a picture of what the build looks like right now. ![Finished Learnboard in its white 3D printed case](JournalPictures/Photos-1-001/2026-12-30_finished-learnboard-in-white-case.jpg). The main difference is the case. I regret making the case so box like. I am not really as sure exacly how to go about doing that while still making it functional(Functional as in it is still practical to use.).

recording links:
https://lapse.hackclub.com/timelapse/gT1oZASS1rSW



For the total time I am including time I did not lapse. If this is an issue then 0.183333333 is the hours that are left
**Total Time spent: 0.5 hours**