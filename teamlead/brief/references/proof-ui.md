# UI proof

How to produce the evidence a `ui` check asks for. The aim is that a second reader can see the result without
running the app, and can tell a pass from a fail by a number or a picture, not by a sentence.

## Before capturing

1. Use the browser tool the session already has. Any tool works if it can open a URL, set a viewport, run script in
   the page, and save a screenshot. If none is available, report the check as `not run`; do not describe the screen
   from the code.
2. Run the real app the way the repository documents. Capture the built screen, not a mock of it.
3. Take the sizes and states from the check. When it names none, use 1280x800 and 390x844, and the states the change
   touches: empty, loading, filled, error, and the focused or open state of anything interactive.

## Capture

For each size and state:

1. Set the viewport, load the page, and wait until the state is on screen. Wait for a visible element, not a delay.
2. Save a full-page screenshot beside the report, named `<screen>-<state>-<width>.png`.
3. Read the values the check names from the page, not from the screenshot. Record the number.

```js
// Size and position of one element.
const box = document.querySelector('[data-testid="sidebar"]').getBoundingClientRect();
({ width: box.width, height: box.height, left: box.left, top: box.top });

// A computed style.
getComputedStyle(document.querySelector('h1')).fontSize;

// Content wider than the viewport: a horizontal scrollbar nobody asked for.
document.documentElement.scrollWidth > document.documentElement.clientWidth;

// Elements that overflow their own box.
[...document.querySelectorAll('*')].filter((el) => el.scrollWidth > el.clientWidth + 1).map((el) => el.tagName);
```

4. Read the console and the network log after the state settles. An uncaught error, a failed request, or a framework
   warning caused by the change is a failed check even when the screenshot looks right.

## For a change to an existing screen

Capture the same sizes and states before the change and after it. Put both paths in the evidence. A reader compares
two pictures faster than they read a description, and a regression outside the edited area shows only this way.

## In the report

```markdown
| 2 | pass | settings-filled-1280.png, settings-filled-390.png; sidebar width 240 at both; no console errors |
| 3 | fail | settings-error-390.png; page scrolls sideways (scrollWidth 412 > 390) |
```

Give the file paths, each measured value with its expected value, and the console result. Say which states you did
not capture and why.

## What this proof does not settle

A screenshot shows that a screen renders; it does not show that it looks good. When the check is about taste, the
proof is `human`: attach the same captures and name who looks.
