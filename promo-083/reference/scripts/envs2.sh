export BLENDER_USER_RESOURCES=/private/tmp/claude-501/s/895131549917/scratchpad/prof45
BB=/Applications/Blender.app/Contents/MacOS/Blender
G=/private/tmp/claude-501/s/895131549917/scratchpad/g
D=/Users/keeganoneill/BlenderAI/claude2blender-promo
mkdir -p $G/night3 $G/leaves3
cp $D/blend/env_night.blend $G/night3/night3.blend
cp $D/blend/env_leaves.blend $G/leaves3/leaves3.blend
$BB -b $G/night3/night3.blend --python-exit-code 3 -P $D/scripts/gen_scene.py -- ENVIRONMENT "Adjust the existing set. The moon light reflects as a clipped white patch on the table at front right: remove it from view. The copper body is nearly black: add a tall soft cool strip at front left so its left third reads with a clean vertical highlight. Make the warm glow on the wall behind the shade clearly visible. Keep everything else" $D/blend/env_night2 > $G/night3.log 2>&1 &
$BB -b $G/leaves3/leaves3.blend --python-exit-code 3 -P $D/scripts/gen_scene.py -- ENVIRONMENT "Adjust the existing set. It is overexposed by about 1.5 stops and flat. Cut the sky fill and world to a quarter, keep the sun as the clear key, and make the shadows strong and clearly leaf-shaped across the wall right behind the lantern and over the table, with about 4:1 contrast. Make the limestone mid-tone warm sand with visible pores and fossils. Highlights must not clip" $D/blend/env_leaves2 > $G/leaves3.log 2>&1 &
wait
grep -h -E "APPLY|RETRY|Error" $G/night3.log $G/leaves3.log | cut -c1-260
$BB -b $D/blend/env_night2.blend --python-exit-code 3 -P $D/scripts/shot3.py -- env=night frames=212 pct=50 spp=64 2>&1 | grep Error
$BB -b $D/blend/env_leaves2.blend --python-exit-code 3 -P $D/scripts/shot3.py -- env=leaves frames=244 pct=50 spp=64 2>&1 | grep Error
echo finished
