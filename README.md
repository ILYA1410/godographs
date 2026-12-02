# Godographs

**English** · **[Русская версия и инструкция](README.ru.md)**

*An interactive travel-time plot for one homogeneous layer over a dipping half-space.*

![English Godographs workspace showing the two travel-time curves, parameter sliders, and export toolbar](docs/workspace-en.png)

In the example above, the direct arrival starts at zero offset. The refracted branch starts farther along the offset axis and crosses the direct branch. Beyond the crossing, the refracted arrival reaches the receiver sooner in this model. Move either slider to see where the branches meet for a different lower-layer velocity or interface dip.

| Fixed in the model | Adjustable in the workspace |
| --- | --- |
| Upper-layer velocity of 600 m/s and perpendicular depth of 15 m | Lower-layer velocity from 1,000 to 3,000 m/s and interface dip from 0° to 20° |

## Download for Windows

**[Download Godographs for Windows x64 (.exe)](https://github.com/ILYA1410/godographs/releases/latest/download/Godographs-Windows-x64.exe)**

Open the downloaded executable and select your language in the top-right corner. On first launch it unpacks the application into `%LOCALAPPDATA%\Godographs\1.0.0`. A separate Python installation is unnecessary.

## Run from source

Use Python 3.10 or later in a desktop environment. From the repository directory, install the dependencies in your Python environment and launch the English or Russian interface.

```sh
python -m pip install -r requirements.txt
python godographs.py --lang en
python godographs.py --lang ru
```

Choose one launch command. The language selector also switches the interface without resetting the current plot.

## Work with the plot

1. Drag the velocity slider in 200 m/s steps or the dip slider in 2° steps. Use the box beside a slider to enter an exact integer within the allowed range.
2. Choose a color for the refracted branch. The direct branch keeps a fixed color so the two are easy to distinguish.
3. Use the plot toolbar to pan, zoom, or save the figure as PNG, PDF, or SVG. **Reset example** restores 2,200 m/s, 18°, and the initial view.

The equations and refracted-branch offset come from the last complete version of the 2020 application. The publication pairs that calculation with one bilingual desktop interface and replaces the old external help link with instructions in the application.

Copyright © 2020 **Ilia Akhmetshin**. [Viewing terms](LICENSE).
