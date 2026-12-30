# How the profile is made

The rack is a 3D scene rendered in Blender. The lettering and displays are added afterwards, so most edits don't need a new render.

| To change | Do this |
|---|---|
| Text on the rack | Edit `compose.py`, then run its two commands (at the top of the file) |
| A project's display | Replace its picture in `displays/`, then run `compose.py` |
| Projects, cables or layout | Edit `layout.py`, render with `rack.py`, then run `compose.py` |

Needs Python with `bpy`, `playwright` and `Pillow`, plus Chrome. The typeface is Archivo, under the SIL Open Font License in `fonts/`.
