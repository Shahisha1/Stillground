#!/usr/bin/env bash
# Starts a real server, places every campsite and checks the blocks, then stops it.
set -euo pipefail
pack=run/world/datapacks/smoke
rm -rf run
mkdir -p "$pack/data/smoke/function" "$pack/data/minecraft/tags/function"
echo 'eula=true' > run/eula.txt
printf '%s\n' online-mode=false function-permission-level=4 pause-when-empty-seconds=0 max-tick-time=-1 level-seed=1 > run/server.properties
echo '{"pack":{"description":"smoke test","min_format":[121,0],"max_format":[121,0]}}' > "$pack/pack.mcmeta"
echo '{"values":["smoke:load"]}' > "$pack/data/minecraft/tags/function/load.json"
printf '%s\n' 'forceload add 0 0 127 15' 'schedule function smoke:run 100t' > "$pack/data/smoke/function/load.mcfunction"

run="$pack/data/smoke/function/run.mcfunction"
expected=0
check() { echo "execute $1 run say PASS $2" >> "$run"; expected=$((expected + 1)); }
x=0
for camp in forest taiga plains snowy; do
  id=stillground:campsite_$camp
  echo "place template $id $x 200 0" >> "$run"
  check "if block $((x + 3)) 201 3 minecraft:campfire[lit=false]" "$camp campfire"
  check "if block $((x + 1)) 201 3 stillground:bedroll" "$camp bedroll"
  check "if data block $((x + 5)) 201 2 {LootTable:\"stillground:chests/campsite\"}" "$camp barrel"
  echo "execute store success storage smoke:r $camp byte 1 run place structure $id $((x + 64)) 200 8" >> "$run"
  check "if data storage smoke:r {$camp:1b}" "$camp structure"
  echo "execute store success storage smoke:r ${camp}_found byte 1 run locate structure $id" >> "$run"
  check "if data storage smoke:r {${camp}_found:1b}" "$camp found in a new world"
  x=$((x + 16))
done
echo 'loot insert 5 201 2 loot stillground:blocks/bedroll' >> "$run"
check 'if data block 5 201 2 Items[{id:"stillground:bedroll"}]' "bedroll drop and barrel loot"
echo 'stop' >> "$run"

timeout 900 ./gradlew runServer --no-daemon 2>&1 | tee run/smoke.log
passed=$(grep -c '\] PASS ' run/smoke.log || true)
echo "Passed $passed of $expected checks"
if grep -iE "(couldn't|failed to|error).*(stillground|smoke)" run/smoke.log; then exit 1; fi
[ "$passed" -eq "$expected" ]
