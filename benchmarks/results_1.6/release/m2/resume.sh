#!/bin/sh
# Starts the driver of M2 again when the container stopped it. On 4
# December the container was stopped twice while M2 ran: at about 06:40 UTC
# with its disk lost (back at 11:05, see ../rebuild/rebuild.sh), and at
# about 13:18 UTC with its disk kept (back at 13:49, the driver gone). With
# the folders of M2 and the environments still there, the records are cut
# to whole lines (save_partial.py, then back) and the driver alone is
# started again; without them, after_restart.sh rebuilds the machine first.
# Each bench resumes where its records stop. Does nothing while the driver
# runs or once M2 has ended.
#   sh resume.sh
D=$(cd "$(dirname "$0")" && pwd)
if grep -q "^--- M2 ends" $D/driver.log; then echo "M2 has ended"; exit 0; fi
if pgrep -f "sh driver.sh fdc4f9e" > /dev/null; then echo "the driver runs"; exit 0; fi
if [ -d /home/user/rel16_m2_run ] && [ -d /home/user/rel16_m2_records ] \
   && [ -x /venv16r/bin/python ] && [ -x /venv151p/bin/python ]; then
  python3 $D/save_partial.py > /dev/null && python3 $D/save_partial.py restore
  cd $D && nohup setsid sh driver.sh fdc4f9e >> driver.log 2>&1 < /dev/null &
  echo "the driver started again at $(date -u +%H:%M) UTC, the folders of M2 kept"
else
  sh $D/after_restart.sh
fi
