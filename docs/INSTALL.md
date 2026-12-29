# Running the Blender scripts

Each script in `blender/` is a standalone build step. Run one with Blender in
background mode, for example:

```bash
blender -b --factory-startup --python-exit-code 1 -P blender/fish.py
```

Scripts write their output next to the project in folders that you create
first. Check the header comment of each file for what it expects.

The scripts depend on conventions from the original project (front `-Y`, up `+Z`,
one unit equals one stud). Some scripts reference names that exist only in that
project; expect to adapt them.
