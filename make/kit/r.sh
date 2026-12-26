# r.sh out scale cols "times"
rm -rf $1; timeout 580 node st.js $1 $2 $4 > $1.log 2>&1; montage $1/*.jpg -resize ${5:-250}x -tile $3x -geometry +2+2 -background '#222' $1.jpg; cut -c1-1200 $1.log | head -20
