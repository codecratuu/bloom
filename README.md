# Bloom

![Ten flowers opening behind a full moon, drawn with letters](preview.gif)

A full moon stays still while ten different flowers open behind it, one on every beat.

[Watch the reel on Instagram](https://www.instagram.com/reel/DhalVWRxZnY/)

## Run it

1. Install [Python](https://www.python.org/downloads/).
2. On this page press **Code**, then **Download ZIP**, and unzip it.
3. Open a terminal in the unzipped folder and run:

```
pip install -r requirements.txt
python codecratu.py
```

It draws every picture first, which takes one or two minutes, and then plays them.

The picture is 180 letters wide and 98 high, so make the terminal full screen and zoom out (Ctrl and minus) until it fits. Press Ctrl+C to stop.

Use a terminal that shows full colour, such as Windows Terminal, iTerm2 or the one in VS Code.

## How it is made

1. The screen is a grid of 180 x 98 cells. Every cell has one letter and one colour, mixed from four smaller dots.
2. `petal()` draws one petal: its outline, a soft shadow behind it, a fold, thin veins, and spots if the flower has them.
3. Every flower is a short function, such as `hibiscus()`, that lists its petals, leaves and stem.
4. `flower(t)` picks the flower for second `t`. A new flower starts small and turned, then opens quickly.
5. `draw(t)` mixes four moments into one while a flower is opening, which makes the blur of fast movement.
6. The moon is a ball with seas and craters. A little of the petals shines through it.
7. Bright cells get heavy letters like `@` and dark cells get light ones like `.`, which is what `RAMP` is for.

## Try changing

- `BEAT`: how many seconds each flower stays
- The order in `FLOWERS`, or write a flower of your own
- `MOON`: how big the moon is
- The letters in `RAMP`

More reels: [@codecratu on Instagram](https://www.instagram.com/codecratu/)

© 2026 codecratu. Free to run and learn from. Please do not repost.
