#!/bin/bash
# usage: shot.sh <name> <window-title-words> <skill file>   (runs on the VM, display :0)
source ~/.bashrc >/dev/null 2>&1
cd ~/cds_work
tag=dvdshot_$1
DISPLAY=:0 virtuoso -replay "$3" -log /home/buet/dvd_pbl_g90/$tag.log >/home/buet/dvd_pbl_g90/$tag.out 2>&1 &
for i in $(seq 1 60); do sleep 2; grep -q "SHOTREADY" /home/buet/dvd_pbl_g90/$tag.log 2>/dev/null && break; done
sleep 6
# wake a blanked screen (does not change any setting)
export DISPLAY=:0; gnome-screensaver-command --deactivate >/dev/null 2>&1; xset s reset; xset dpms force on >/dev/null 2>&1; sleep 3
case "$2" in visualization) timeout 30 python /home/buet/dvd_pbl_g90/fitwin.py;; esac
DISPLAY=:0 timeout 30 python ~/dvd_pbl_g90/grab.py ~/dvd_pbl_g90/$1.png "$2"
# close only the Virtuoso started here
for p in $(ps -eo pid,args | grep "$tag.log" | grep -v grep | awk '{print $1}'); do kill $p 2>/dev/null; done
sleep 3
