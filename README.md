# Hover-board
# Virtual Keyboard (Revive)

> Revive of an old project. Original by Mohamed Alaoui Mhamdi. I optimized it and updated the libraries.

## How it works

- webcam tracks your hand (mediapipe hand landmarker)
- point with your index finger over a key
- pinch your index finger and thumb together to press it
- keys get typed into whatever window is active (via pynput)

Special keys:

| key | what it does |
|-----|--------------|
| SP  | space |
| CL  | backspace |
| APR | switch between uppercase and lowercase |

Press `q` in the camera window to quit.

## Install

Needs Python 3.x and a webcam.

```bash
git clone https://github.com/[your-username]/[repo-name].git
cd [repo-name]
pip install mediapipe==1.4.0
pip install numpy==2.5.5
pip install opencv-contrib-python
pip install pynput
```

or just:

```bash
pip install -r requirements.txt
```

## Run

```bash
python virtual_keyboard.py
```

The hand model (`hand_landmarker.task`) is included. If it's missing, the script downloads it on first run.

## Changes in this revive

- optimization
- updated libraries

## Credits

- Original project by Mohamed Alaoui Mhamdi ([original repo](https://github.com/original-link-here](https://github.com/MohamedAlaouiMhamdi/virtual_keyboard))
- Optimization and updated libraries by Tyler

## License

MIT. See [LICENSE](LICENSE).
