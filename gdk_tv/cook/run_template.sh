#!/bin/bash
cd /home/user/gdk/f
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
rm -f job.log seg_*.mp4
FF=$(python3 -c "import importlib.util as u;s=u.spec_from_file_location('G','/home/user/gdk/render.py');g=u.module_from_spec(s);s.loader.exec_module(g);print(g._ffmpeg())")
nice -n 19 python3 cook.py audio >> job.log 2>&1
for a in 0 240 480 720 960 1200 1440 1680 1920 2160 2400; do
  nice -n 19 python3 cook.py seg $a $((a+240)) >> job.log 2>&1
done
rm -f list.txt; for a in 0 240 480 720 960 1200 1440 1680 1920 2160 2400; do echo "file seg_$(printf %04d $a).mp4" >> list.txt; done
nice -n 19 $FF -y -v error -f concat -i list.txt -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest cat.mp4 >> job.log 2>&1
nice -n 19 $FF -y -v error -i cat.mp4 -vf eq=saturation=1.18 -c:v libx264 -preset veryfast -crf 20 -threads 1 -pix_fmt yuv420p -c:a copy -movflags +faststart sample.mp4 >> job.log 2>&1
echo DONE >> job.log
