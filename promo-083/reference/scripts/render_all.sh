export BLENDER_USER_RESOURCES=/private/tmp/claude-501/s/895131549917/scratchpad/prof45
BB=/Applications/Blender.app/Contents/MacOS/Blender
cd /Users/keeganoneill/BlenderAI/claude2blender-promo/scripts
$BB -b ../blend/ui_exploded.blend --python-exit-code 3 -P shot4.py -- full=1 > ../renders/s4.log 2>&1
$BB -b ../blend/env_night2.blend --python-exit-code 3 -P shot3.py -- env=night > ../renders/night.log 2>&1
$BB -b ../blend/env_leaves.blend --python-exit-code 3 -P shot3.py -- env=leaves > ../renders/leaves.log 2>&1
$BB -b ../blend/env_gradient.blend --python-exit-code 3 -P shot3.py -- env=gradient > ../renders/gradient.log 2>&1
$BB -b ../blend/env_blinds.blend --python-exit-code 3 -P shot3.py -- env=blinds > ../renders/blinds.log 2>&1
$BB -b ../blend/base.blend --python-exit-code 3 -P shot6.py -- full=1 > ../renders/s6.log 2>&1
$BB -b ../blend/base.blend --python-exit-code 3 -P shot1.py -- full=1 > ../renders/s1b.log 2>&1
ls ../renders/*/ | wc -l
grep -l "Error" ../renders/*.log
