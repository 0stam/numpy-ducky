# Numpy ducky

Numpy ducky (based on [Flexbox Froggy](https://flexboxfroggy.com)) is a story-driven experience designed to teach you the basics of NumPy by helping ducks get into water. It runs in the browser, so there is nothing to install.

**You can play NumPy ducky [here](https://0stam.github.io/numpy-ducky/)**

> Note: the original game was written in Python with Qt. Since it was a distribution and accessibility nightmare, we decided to vibe-rewrite it to a browser game, which is currently present in the repo.

### Table of contents:

- [How to use](#how-to-use)
- [Specification](#specification)
- [Building and running](#building-and-running)
- [Publishing](#publishing)

## How to use

Right after opening the game, you will be greeted with the welcoming screen:
![Welcoming screen](assets/docs/welcoming_screen.png)<br>
As you can see, the game is divided into 3 crucial sections:

- description - at top-left is to teach and explain new learning techniques related to numpy,
- code task - below it is to check the actual understanding of the user,
- visualisation - at the right is to visualise the user's answer and help them understand their query.

And here is how it works:

- wrong answer, projected on the visualisation:
  ![Wrong answer projected on the visualisation](assets/docs/wrong_screen.png)<br>
- sometimes the query can't be visualised, so the error is shown, exactly as NumPy would put it:
  ![Wrong answer with an error](assets/docs/wrong_screen_2.png)<br>
- and finally the correct answer:
  ![Correct answer](assets/docs/correct_screen.png)<br>

Arrays with 3 dimensions are shown in 3D:
![3D level](assets/docs/3D_support.png)<br>

| To               | Mouse                                              | Touch screen          |
| ---------------- | -------------------------------------------------- | --------------------- |
| turn the picture | drag                                               | drag with one finger  |
| zoom             | wheel or drag with the right button                | pinch                 |
| move the picture | drag with the middle button or while holding Shift | drag with two fingers |

### In a classroom

- The address contains the level number, so a link ending with `#18` opens level 18.
- Once the game has fully loaded, it works without an internet connection.

## Specification

The game is a static page written in TypeScript. There is no backend, and Python doesn't run in the browser: the game has its own implementation of NumPy indexing, tested against answers recorded from real Python and NumPy.

### Tools and libraries

- Three.js - https://threejs.org
- Vite - https://vite.dev
- Vitest - https://vitest.dev
- Playwright - https://playwright.dev

### Project layout

| Path             | Contents                                                                        |
| ---------------- | ------------------------------------------------------------------------------- |
| `assets/`        | Levels and the original fonts, pictures and models                              |
| `src/evaluator/` | Python and NumPy behaviour                                                      |
| `src/game/`      | Levels and answer checking                                                      |
| `src/ui/`        | Interface                                                                       |
| `src/view/`      | 2D and 3D visualisation                                                         |
| `src/assets/`    | Optimised versions of the files in `assets/`                                    |
| `tests/`         | Tests and the data recorded from NumPy and from the desktop version of the game |
| `tools/`         | Scripts that prepare assets and record NumPy's answers                          |

## Building and running

You need [Node.js](https://nodejs.org) 22 or newer.

```bash
git clone https://github.com/0stam/numpy-ducky.git
cd numpy-ducky

# install dependencies
npm install

# run locally
npm run dev

# build into ./dist/
npm run build
```

### Testing

```bash
# game logic
npm test

# the whole game in a browser
npx playwright install chromium
npm run test:page
```

### Recording NumPy's answers

`tests/fixtures/reference.json` holds the answers of real Python and NumPy to thousands of inputs. To record them again, for example with a newer version of NumPy, run this with NumPy installed:

```bash
python tools/record_reference.py
```

To check a much larger set:

```bash
python tools/record_reference.py --full --out full.json
REFERENCE=full.json npx vitest run tests/unit/reference.test.ts
```

### Changing assets

Run `python tools/build_fonts.py` after using new characters in the levels, and `node tools/pack-duck.mjs` after changing the duck model. Both scripts explain what they need.

## Troubleshoot

If at any point, any error occured, feel free to share in the issues tab.

## License

The game is available under the [MIT license](LICENSE). Licenses of the libraries and fonts it uses are in [public/licenses.txt](public/licenses.txt).
