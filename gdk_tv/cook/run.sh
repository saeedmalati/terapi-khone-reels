#!/bin/bash
cd /home/user/gdk
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
nice -n 19 python3 cook.py audio >> job.log 2>&1
for a in 0 240 480 720 960 1200; do
  nice -n 19 python3 cook.py seg $a $((a+240)) >> job.log 2>&1
done
rm -f list.txt; for a in 0 240 480 720 960 1200; do echo "file seg_$(printf %04d $a).mp4" >> list.txt; done
FF=$(python3 -c "import importlib.util as u;s=u.spec_from_file_location('G','render.py');g=u.module_from_spec(s);s.loader.exec_module(g);print(g._ffmpeg())")
nice -n 19 $FF -y -v error -f concat -i list.txt -i audio.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart sample.mp4 >> job.log 2>&1
echo DONE >> job.log
