I've created a complete, self-contained HTML comparison tool for Italian energy offers, using only the provided data and working fully offline.
```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronta Offerte Luce · Papernest Style</title>
    <style>
        /* ── RESET & BASE ── */
        *,
        *::before,
        *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        html {
            font-size: 16px;
            scroll-behavior: smooth;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: #f3f1ee;
            color: #1e1a18;
            line-height: 1.5;
            padding: 2rem 1.5rem 4rem;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        /* ── LAYOUT CONTAINER ── */
        .app {
            max-width: 1300px;
            width: 100%;
        }

        /* ── HEADER ── */
        .header {
            margin-bottom: 2.2rem;
        }

        .header__top {
            display: flex;
            flex-wrap: wrap;
            align-items: baseline;
            justify-content: space-between;
            gap: 0.75rem;
        }

        .header__title {
            font-size: 1.9rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #162b3c;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }

        .header__title small {
            font-size: 1rem;
            font-weight: 400;
            color: #6b7a85;
            letter-spacing: 0;
            margin-left: 0.3rem;
        }

        .header__badge {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            background: #dce5eb;
            color: #1f3a4b;
            padding: 0.25rem 0.9rem;
            border-radius: 100px;
            white-space: nowrap;
        }

        .header__sub {
            color: #4f5d69;
            font-size: 0.95rem;
            margin-top: 0.3rem;
            display: flex;
            flex-wrap: wrap;
            gap: 深厚0.5rem 2rem;
        }

        .header__sub span {
            background: rgba(0, 0, 0, 0.04);
            padding: 0.15rem 0.7rem;
            border-radius: 6px;
            font-size: 0.85rem;
        }

        /* ── CONTROLS BAR ── */
        .controls {
            background: #ffffff;
            border-radius: 18px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04), 0 1px 3px rgba(0, 0, 0, 0.05);
            padding: 1.2rem 1.6rem;
            margin-bottom: 2rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 1.2rem 2.2rem;
        }

        .control-group {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.5rem 0.9rem;
        }

        .control-group__label {
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #5f6e7a;
        }

        .filter-btn {
            background: transparent;
            border: 1.5px solid #d5dde3;
            border-radius: 100px;
            padding: 0.3rem 1.2rem;
            font-size: 0.85rem;
            font-weight: 500;
            color: #2d3f4d;
            cursor: pointer;
            transition: all 0.2s ease;
            font-family: inherit;
            line-height: 1.4;
        }

        .filter-btn:hover {
            border-color: #8fa8b9;
            background: #f0f4f7;
        }

        .filter-btn.active {
            background: #162b3c;
            border-color: #162b3c;
            color: #fff;
        }

        .filter-btn.active:hover {
            background: #1e3a4f;
            border-color: #1e3a4f;
        }

        .sort-select {
            font-family: inherit;
            font-size: 0.85rem;
            font-weight: 500;
            padding: 0.3rem 2.2rem 0.3rem 1.2rem;
            border: 1.5px solid #d5dde3;
            border-radius: 100px;
            background: #fff url('data:image/svg+xml;charset=utf-8,%3Csvg xmlns="http://www.w3.org/2000/svg