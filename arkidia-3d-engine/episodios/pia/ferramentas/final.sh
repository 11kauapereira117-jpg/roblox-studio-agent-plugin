# final.sh : legenda + contraste por bloco (4 juntos), emenda, som e conferencia
S=/tmp/claude-0/s/796749073103/scratchpad; R=/home/user/roblox-studio-agent-plugin/arkidia-3d-engine; cd $S/ep3; mkdir -p fecho; export S
um(){ n=$1; t=$(python3 -c "print(int('$n')/30)"); ffmpeg -v error -y -i fin/$n.mp4 -vf "eq=contrast=1.09:saturation=1.10:gamma=.97,setpts=PTS+$t/TB,ass=leg.ass:fontsdir=fontes,setpts=PTS-STARTPTS,format=yuv420p" -r 30 -an -c:v libx264 -preset fast -crf 18 -threads 1 -bf 2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 fecho/$n.mp4; }
export -f um; for f in fin/????.mp4; do n=$(basename $f .mp4); [ -s fecho/$n.mp4 ] || echo $n; done | xargs -r -P${1:-4} -I{} bash -c 'um {}'
