Three.js is used only for perspective projection. In the project root obtain the exact offline dependency if missing with the following commands. The module and outputs remain ignored.
```sh
mkdir -p build/three
(cd build/three && npm pack three@0.180.0 --ignore-scripts && tar -xzf three-0.180.0.tgz package/build/three.cjs)
python3 -m pbs build episodes/salt_run --blocking three --preview
python3 -m pbs build episodes/salt_run --blocking three
python3 -m pbs build episodes/salt_run --blocking flat
```
Alternatively set PBS_THREE to an existing three.cjs. The flat control uses the same geometry with a front-view perspective approximation. Three.js provides animated orbit matrices. Neither mode uses a generative provider.
